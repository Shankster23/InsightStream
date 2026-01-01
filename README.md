# InsightStream - AI-Powered Multimodal Meeting Intelligence Platform

Transform your meeting recordings into searchable, intelligent knowledge bases using AI-powered transcription and analysis.

## Overview

InsightStream automatically:
- Transcribes speech from meeting recordings using OpenAI Whisper
- Extracts timestamped segments for easy navigation
- Provides a searchable transcript with timestamp-based playback
- Offers a clean, modern web interface for managing meetings

## Tech Stack

### Backend
- **FastAPI** - Modern, fast web framework for building APIs
- **SQLAlchemy** - Async ORM for database management
- **OpenAI Whisper** - State-of-the-art speech recognition
- **Transformers** - Hugging Face library for ML models
- **PostgreSQL/SQLite** - Database (SQLite for development)

### Frontend
- **Next.js 15** - React framework with App Router
- **TypeScript** - Type-safe development
- **Tailwind CSS** - Utility-first styling
- **Axios** - HTTP client for API calls

## Project Structure

```
InsightStream/
├── backend/                # FastAPI backend
│   ├── app/
│   │   ├── api/           # API endpoints
│   │   ├── models/        # Database models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic (transcription)
│   │   ├── db/            # Database configuration
│   │   └── utils/         # Utility functions
│   ├── data/              # SQLite database storage
│   ├── uploads/           # Uploaded meeting files
│   ├── main.py            # FastAPI app entry point
│   └── requirements.txt   # Python dependencies
└── frontend/              # Next.js frontend
    ├── app/               # Next.js pages
    ├── components/        # React components
    ├── lib/               # API client and utilities
    └── package.json       # Node dependencies
```

## Getting Started

### Prerequisites

**Backend:**
- Python 3.9+
- pip

**Frontend:**
- Node.js 18+
- npm

### Installation

#### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Run the server
python main.py
```

The backend will start at `http://localhost:8000`

API documentation available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

#### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

The frontend will start at `http://localhost:3000`

## Features

### Current Features
- Upload audio/video meeting recordings
- Automatic speech-to-text transcription using Whisper
- Timestamped transcript segments
- Meeting management (list, view, delete)
- Real-time status updates during transcription
- Responsive, modern UI with dark mode support

### Planned Features (Portfolio Enhancement)
- **Speaker Diarization** - Identify who spoke what
- **Meeting Summarization** - AI-generated summaries per topic
- **Q&A Interface** - "ChatGPT for your meetings"
- **Visual Document Retrieval** - Link slides to transcript
- **Semantic Search** - Search by topics, not just keywords
- **Action Item Extraction** - Automatically identify tasks
- **Integrations** - Slack, Notion, Google Calendar

## API Endpoints

### Meetings

- `POST /api/v1/meetings/upload` - Upload and transcribe a meeting
- `GET /api/v1/meetings/` - List all meetings (paginated)
- `GET /api/v1/meetings/{id}` - Get meeting details with transcript
- `DELETE /api/v1/meetings/{id}` - Delete a meeting

## Database Schema

### Meeting
- `id` - Primary key
- `title` - Meeting title
- `file_path` - Path to uploaded file
- `file_name` - Original filename
- `file_size` - File size in bytes
- `duration` - Audio duration in seconds
- `status` - Transcription status (pending/processing/completed/failed)
- `created_at`, `updated_at`, `transcribed_at` - Timestamps

### TranscriptSegment
- `id` - Primary key
- `meeting_id` - Foreign key to Meeting
- `segment_index` - Order in transcript
- `start_time`, `end_time` - Timestamp in seconds
- `text` - Transcribed text

## Configuration

### Backend (.env)
```
APP_NAME=InsightStream
DEBUG=True
DATABASE_URL=sqlite+aiosqlite:///./data/insightstream.db
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE=524288000  # 500MB
WHISPER_MODEL_ID=openai/whisper-large-v3
WHISPER_DEVICE=auto  # auto/cuda/mps/cpu
CORS_ORIGINS=["http://localhost:3000"]
```

### Frontend (.env.local)
```
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

## Supported File Formats

Audio: MP3, WAV, M4A, FLAC, AAC, OGG, WMA
Video: MP4, AVI, MOV

## Development

### Backend Development
```bash
cd backend
source venv/bin/activate
python main.py  # Runs with auto-reload
```

### Frontend Development
```bash
cd frontend
npm run dev  # Runs with hot reload
```

## Resume & Portfolio Highlights

**Key Achievements:**
- End-to-end full-stack ML application (frontend, backend, ML pipeline)
- Real-world business value (productivity SaaS, meeting intelligence)
- Multimodal AI integration (audio transcription, future: vision, NLP)
- Production-ready architecture (async API, background tasks, database)
- Modern tech stack (FastAPI, Next.js, Transformers, Whisper)

**Resume Bullet Example:**
> Built InsightStream, an AI-powered meeting intelligence platform integrating OpenAI Whisper and Hugging Face models to auto-transcribe recordings and generate searchable, timestamped transcripts. Designed a scalable FastAPI + PostgreSQL backend and React-based dashboard, reducing manual note-taking by 90%.

## Performance Notes

**Whisper Model Options:**
- `whisper-tiny` - Fastest, least accurate (~1GB RAM)
- `whisper-base` - Good balance (~1GB RAM)
- `whisper-small` - Better accuracy (~2GB RAM)
- `whisper-medium` - High accuracy (~5GB RAM)
- `whisper-large-v3` - Best accuracy (~10GB RAM, GPU recommended)

For development: Use `whisper-base` or `whisper-small`
For production: Use `whisper-large-v3` with GPU

## Troubleshooting

**Backend won't start:**
- Ensure Python 3.9+ is installed
- Check all dependencies installed: `pip install -r requirements.txt`
- Verify `.env` file exists with correct settings

**Frontend won't start:**
- Ensure Node.js 18+ is installed
- Run `npm install` to install dependencies
- Check `.env.local` has correct API URL

**Transcription fails:**
- Check available memory (Whisper models are large)
- Try smaller model in `.env`: `WHISPER_MODEL_ID=openai/whisper-base`
- Verify file format is supported

## License

MIT License - feel free to use for your portfolio!

## Contributing

This is a portfolio project, but suggestions and improvements are welcome!
