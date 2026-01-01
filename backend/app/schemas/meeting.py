from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from app.models.database import TranscriptionStatus


class TranscriptSegmentBase(BaseModel):
    segment_index: int
    start_time: float
    end_time: float
    text: str


class TranscriptSegmentResponse(TranscriptSegmentBase):
    id: int
    meeting_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class MeetingBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)


class MeetingCreate(MeetingBase):
    pass


class MeetingResponse(MeetingBase):
    id: int
    file_name: str
    file_size: int
    duration: Optional[float] = None
    mime_type: str
    status: TranscriptionStatus
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    transcribed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class MeetingDetailResponse(MeetingResponse):
    transcript_segments: List[TranscriptSegmentResponse] = []
    summary: Optional[str] = None

    class Config:
        from_attributes = True


class MeetingListResponse(BaseModel):
    meetings: List[MeetingResponse]
    total: int
