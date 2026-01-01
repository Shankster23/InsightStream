# InsightStream Backend

FastAPI backend for InsightStream - AI-Powered Meeting Intelligence Platform

## Tech Stack

- **FastAPI** - High-performance async web framework
- **SQLAlchemy** - Async ORM for database operations
- **OpenAI Whisper** - Speech recognition via Transformers
- **Uvicorn** - ASGI server
- **SQLite/PostgreSQL** - Database (SQLite for dev)

## Project Structure

```
backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── __init__.py      # API router configuration
│   │       └── endpoints/
│   │           └── meetings.py   # Meeting endpoints
│   ├── models/
│   │   └── database.py          # SQLAlchemy models
│   ├── schemas/
│   │   └── meeting.py           # Pydantic schemas
│   ├── services/
│   │   └── transcription.py     # Whisper service
│   ├── db/
│   │   └── session.py           # Database session management
│   └── utils/
│       └── file_utils.py        # File handling utilities
├── data/                        # SQLite database
├── uploads/                     # Uploaded files
├── main.py                      # FastAPI app entry point
├── requirements.txt             # Python dependencies
└── .env                         # Environment configuration
```

## Setup

### 1. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env with your configuration
```

### 4. Run Server

```bash
# Development (with auto-reload)
python main.py

# Production
uvicorn main:app --host 0.0.0.0 --port 8000
```

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Health Check
```
GET /health
```

### Upload Meeting
```
POST /api/v1/meetings/upload
Content-Type: multipart/form-data

Form Data:
- file: audio/video file
- title: meeting title

Response: Meeting object with status
```

### List Meetings
```
GET /api/v1/meetings/?skip=0&limit=20

Response: { meetings: [...], total: number }
```

### Get Meeting Detail
```
GET /api/v1/meetings/{id}

Response: Meeting with transcript_segments array
```

### Delete Meeting
```
DELETE /api/v1/meetings/{id}

Response: 204 No Content
```

## Database Models

### Meeting
```python
id: int
title: str
file_path: str
file_name: str
file_size: int
duration: float | None
mime_type: str
status: TranscriptionStatus  # pending/processing/completed/failed
error_message: str | None
created_at: datetime
updated_at: datetime
transcribed_at: datetime | None
```

### TranscriptSegment
```python
id: int
meeting_id: int
segment_index: int
start_time: float  # seconds
end_time: float    # seconds
text: str
created_at: datetime
```

## Transcription Service

The transcription service uses OpenAI Whisper via Hugging Face Transformers:

```python
from app.services.transcription import transcription_service

result = transcription_service.transcribe("/path/to/audio.mp3")
# Returns: { text: str, segments: [...], duration: float }
```

**Device Selection:**
- Auto-detects GPU (CUDA/MPS) if available
- Falls back to CPU
- Configure via `WHISPER_DEVICE` in `.env`

**Model Selection:**
- Default: `openai/whisper-large-v3` (best accuracy)
- For faster processing: `openai/whisper-base`
- Configure via `WHISPER_MODEL_ID` in `.env`

## Background Tasks

Transcription runs as a background task to avoid blocking uploads:

1. User uploads file
2. API immediately returns meeting record with `status="pending"`
3. Background task processes transcription
4. Status updates to `processing` → `completed` or `failed`

Frontend can poll for status updates.

## Configuration Options

### .env File

```bash
# App
APP_NAME=InsightStream
DEBUG=True

# Database
DATABASE_URL=sqlite+aiosqlite:///./data/insightstream.db

# File Storage
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE=524288000  # 500MB in bytes

# Whisper
WHISPER_MODEL_ID=openai/whisper-large-v3
WHISPER_DEVICE=auto  # auto/cuda/mps/cpu

# API
API_V1_PREFIX=/api/v1
CORS_ORIGINS=["http://localhost:3000"]
```

## Error Handling

All endpoints return standardized error responses:

```json
{
  "detail": "Error message here"
}
```

Status codes:
- `400` - Bad request (invalid file, missing fields)
- `404` - Resource not found
- `500` - Internal server error

## Performance Optimization

**Model Loading:**
- Models are lazy-loaded on first transcription
- Cached in memory for subsequent requests

**Database:**
- Async SQLAlchemy for non-blocking I/O
- Indexed queries for fast lookups

**File Handling:**
- Streamed uploads for large files
- Background processing for transcription

## Development

### Run Tests (TODO)
```bash
pytest
```

### Code Formatting
```bash
black .
isort .
```

### Type Checking
```bash
mypy .
```

## Deployment Considerations

### Production Database
Switch to PostgreSQL for production:
```bash
DATABASE_URL=postgresql+asyncpg://user:pass@host/db
```

### GPU Support
For faster transcription, deploy on GPU instance:
- AWS: p3.2xlarge
- GCP: n1-standard-4 with T4 GPU
- Azure: NC6s_v3

### Environment Variables
Set production values:
```bash
DEBUG=False
CORS_ORIGINS=["https://yourfrontend.com"]
MAX_UPLOAD_SIZE=1073741824  # 1GB
```

### File Storage
Use cloud storage for production:
- AWS S3
- Google Cloud Storage
- Azure Blob Storage

## Troubleshooting

**Import errors:**
```bash
pip install -r requirements.txt
```

**Database errors:**
```bash
rm -rf data/
# Restart server to recreate database
```

**Out of memory:**
- Use smaller Whisper model
- Reduce batch_size in transcription.py
- Add memory limits to Docker container

**CORS errors:**
- Check CORS_ORIGINS in .env
- Ensure frontend URL is included

## Next Steps

Future enhancements:
- Speaker diarization (Pyannote)
- Summarization (T5, BART)
- Question answering (RAG with embeddings)
- Vector search (Pinecone, Milvus)
- Real-time transcription (WebSocket)
