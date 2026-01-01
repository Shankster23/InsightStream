from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from typing import List
import os
import shutil
from datetime import datetime

from app.db.session import get_db
from app.models.database import Meeting, TranscriptSegment, TranscriptionStatus
from app.schemas.meeting import (
    MeetingCreate,
    MeetingResponse,
    MeetingDetailResponse,
    MeetingListResponse,
)
from app.utils.file_utils import get_upload_path, is_audio_file, get_file_size, delete_file
from app.services.transcription import transcription_service
from app.services.summarization import summarization_service
from app.services.qa import qa_service

router = APIRouter()


async def process_transcription(meeting_id: int, file_path: str):
    """Background task to process transcription"""
    from app.db.session import AsyncSessionLocal

    async with AsyncSessionLocal() as session:
        try:
            # Update status to processing
            result = await session.execute(select(Meeting).where(Meeting.id == meeting_id))
            meeting = result.scalar_one_or_none()

            if not meeting:
                return

            meeting.status = TranscriptionStatus.PROCESSING
            await session.commit()

            # Transcribe audio
            transcription_result = transcription_service.transcribe(file_path)

            # Save segments
            segments = []
            for segment_data in transcription_result["segments"]:
                segment = TranscriptSegment(
                    meeting_id=meeting_id,
                    segment_index=segment_data["segment_index"],
                    start_time=segment_data["start_time"],
                    end_time=segment_data["end_time"],
                    text=segment_data["text"],
                )
                session.add(segment)
                segments.append(segment_data)

            # Generate summary
            print(f"📝 Generating summary for meeting {meeting_id}...")
            full_text = transcription_result["text"]
            summary = summarization_service.summarize(full_text)
            meeting.summary = summary

            # Create embeddings index
            print(f"🧠 Creating embeddings index for meeting {meeting_id}...")
            index_path = qa_service.create_index(meeting_id, segments)
            meeting.embeddings_index_path = index_path

            # Update meeting
            meeting.duration = transcription_result["duration"]
            meeting.status = TranscriptionStatus.COMPLETED
            meeting.transcribed_at = datetime.utcnow()
            meeting.error_message = None

            await session.commit()
            print(f"✅ Transcription, summarization, and indexing completed for meeting {meeting_id}")

        except Exception as e:
            print(f"❌ Transcription failed for meeting {meeting_id}: {str(e)}")

            # Update meeting status to failed
            result = await session.execute(select(Meeting).where(Meeting.id == meeting_id))
            meeting = result.scalar_one_or_none()

            if meeting:
                meeting.status = TranscriptionStatus.FAILED
                meeting.error_message = str(e)
                await session.commit()


@router.post("/upload", response_model=MeetingResponse, status_code=201)
async def upload_meeting(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    title: str = Form(...),
    db: AsyncSession = Depends(get_db),
):
    """Upload a meeting audio/video file and start transcription"""

    # Validate file
    if not is_audio_file(file.filename):
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Supported formats: mp3, wav, m4a, flac, aac, ogg, wma, mp4, avi, mov"
        )

    # Check file size
    max_size = int(os.getenv("MAX_UPLOAD_SIZE", 524288000))  # 500MB default

    # Save file
    try:
        upload_path = get_upload_path(file.filename)

        with open(upload_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        file_size = get_file_size(str(upload_path))

        if file_size > max_size:
            delete_file(str(upload_path))
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Maximum size: {max_size / 1024 / 1024}MB"
            )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    # Create meeting record
    meeting = Meeting(
        title=title,
        file_path=str(upload_path),
        file_name=file.filename,
        file_size=file_size,
        mime_type=file.content_type or "application/octet-stream",
        status=TranscriptionStatus.PENDING,
    )

    db.add(meeting)
    await db.commit()
    await db.refresh(meeting)

    # Start transcription in background
    background_tasks.add_task(process_transcription, meeting.id, str(upload_path))

    return meeting


@router.get("/", response_model=MeetingListResponse)
async def list_meetings(
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
):
    """List all meetings with pagination"""

    # Get total count
    count_query = select(func.count(Meeting.id))
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Get meetings
    query = select(Meeting).order_by(Meeting.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    meetings = result.scalars().all()

    return MeetingListResponse(meetings=meetings, total=total)


@router.get("/{meeting_id}", response_model=MeetingDetailResponse)
async def get_meeting(
    meeting_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get a specific meeting with transcript segments"""

    # Eagerly load transcript segments using selectinload
    query = (
        select(Meeting)
        .options(selectinload(Meeting.transcript_segments))
        .where(Meeting.id == meeting_id)
    )
    result = await db.execute(query)
    meeting = result.scalar_one_or_none()

    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    return meeting


@router.delete("/{meeting_id}", status_code=204)
async def delete_meeting(
    meeting_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Delete a meeting and its associated file"""

    query = select(Meeting).where(Meeting.id == meeting_id)
    result = await db.execute(query)
    meeting = result.scalar_one_or_none()

    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    # Delete file
    delete_file(meeting.file_path)

    # Delete from database (cascade will delete segments)
    await db.delete(meeting)
    await db.commit()

    return None
