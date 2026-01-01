from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import get_db
from app.models.database import Meeting
from app.services.qa import qa_service

router = APIRouter()


class QuestionRequest(BaseModel):
    question: str


class QuestionResponse(BaseModel):
    question: str
    answer: str
    sources: list


@router.post("/{meeting_id}/ask", response_model=QuestionResponse)
async def ask_question(
    meeting_id: int,
    request: QuestionRequest,
    db: AsyncSession = Depends(get_db),
):
    """Ask a question about a meeting using RAG"""

    # Check if meeting exists and has embeddings
    query = select(Meeting).where(Meeting.id == meeting_id)
    result = await db.execute(query)
    meeting = result.scalar_one_or_none()

    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    if not meeting.embeddings_index_path:
        raise HTTPException(
            status_code=400,
            detail="Meeting has not been indexed yet. Please wait for transcription to complete."
        )

    # Answer the question
    try:
        result = qa_service.answer_question(meeting_id, request.question)
        return QuestionResponse(
            question=request.question,
            answer=result["answer"],
            sources=result["sources"]
        )
    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Embeddings index not found. Please re-transcribe the meeting."
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error answering question: {str(e)}")
