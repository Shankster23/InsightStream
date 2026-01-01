# InsightStream - Quick Start Guide

## Current Status ✅

Your InsightStream project is set up and the **backend is running**!

### Backend (Running ✅)
- **URL**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health**: http://localhost:8000/health
- **Database**: SQLite at `backend/data/insightstream.db`

### Frontend (Needs Node.js ⏳)
- Code ready in `frontend/` directory
- Waiting for Node.js installation

---

## Backend Usage

The backend is currently running in the background. Here's what you can do:

### API Endpoints

**Upload a meeting:**
```bash
curl -X POST http://localhost:8000/api/v1/meetings/upload \
  -F "title=Team Standup" \
  -F "file=@/path/to/audio.mp3"
```

**List meetings:**
```bash
curl http://localhost:8000/api/v1/meetings/
```

**Get meeting details:**
```bash
curl http://localhost:8000/api/v1/meetings/1
```

**Delete meeting:**
```bash
curl -X DELETE http://localhost:8000/api/v1/meetings/1
```

### Test with Interactive Docs

Open http://localhost:8000/docs in your browser to test the API interactively with Swagger UI.

---

## Frontend Setup (Next Steps)

### 1. Install Node.js

**Option A: Using Homebrew** (recommended)
```bash
# Install Homebrew (if not installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Node.js
brew install node
```

**Option B: Direct Download**
- Visit https://nodejs.org/
- Download macOS ARM64 installer (LTS version)
- Run the .pkg file

### 2. Install Frontend Dependencies

Once Node.js is installed:
```bash
cd frontend
npm install
```

### 3. Run Frontend

```bash
npm run dev
```

Frontend will be available at: http://localhost:3000

---

## Full Stack Demo

Once both are running:

1. **Backend**: http://localhost:8000
2. **Frontend**: http://localhost:3000

### Upload a Meeting

1. Go to http://localhost:3000
2. Fill in the upload form:
   - **Title**: "Team Meeting - Dec 25"
   - **File**: Select an audio/video file (MP3, WAV, MP4, etc.)
3. Click "Upload & Transcribe"
4. Watch the status update from "Pending" → "Processing" → "Completed"
5. Click on the meeting to view the transcript

---

## Managing the Backend

### Check if running:
```bash
curl http://localhost:8000/health
```

### Stop the backend:
```bash
# Find the process
ps aux | grep "python main.py"

# Kill it
kill -9 <PID>
```

### Restart the backend:
```bash
cd /Users/srishasankamadduri/InsightStream/backend
source venv/bin/activate
python main.py
```

---

## Testing with Sample Audio

If you need test audio files:

1. **Record a voice memo** on your Mac (QuickTime Player → File → New Audio Recording)
2. **Download a sample**: https://www2.cs.uic.edu/~i101/SoundFiles/
3. **Generate text-to-speech**: `say -o test.aiff "This is a test meeting recording"`

---

## Troubleshooting

### Backend won't start
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

### Database issues
```bash
rm -rf backend/data/insightstream.db
# Restart server - it will recreate the database
```

### Out of memory during transcription
Edit `backend/.env` and use a smaller model:
```
WHISPER_MODEL_ID=openai/whisper-base
```

---

## What's Next?

### Working Features ✅
- Upload audio/video files
- Automatic transcription with Whisper
- Timestamped transcript segments
- Meeting management (list, view, delete)
- RESTful API with documentation

### Future Enhancements 🚀
- **Speaker Diarization** - Identify who said what
- **Summarization** - AI-generated meeting summaries
- **Q&A Interface** - Ask questions about meetings
- **Search** - Semantic search across transcripts
- **Action Items** - Automatically extract tasks
- **Integrations** - Slack, Notion, Calendar

---

## Project Info

**Backend**: FastAPI + SQLAlchemy + Whisper + PyTorch
**Frontend**: Next.js + TypeScript + Tailwind CSS
**Database**: SQLite (development) / PostgreSQL (production)

**Repository**: InsightStream - AI Meeting Intelligence Platform
**Your Setup**: macOS ARM64 (Apple Silicon)

---

Enjoy using InsightStream! 🎉
