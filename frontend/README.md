# InsightStream Frontend

AI-Powered Multimodal Meeting Intelligence Platform - Frontend Application

## Tech Stack

- **Framework**: Next.js 15 with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **HTTP Client**: Axios

## Getting Started

### Prerequisites

- Node.js 18+ and npm

### Installation

```bash
npm install
```

### Development

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) to view the application.

### Build

```bash
npm run build
npm start
```

## Project Structure

```
frontend/
├── app/                    # Next.js app router pages
│   ├── layout.tsx         # Root layout with navigation
│   ├── page.tsx           # Home/Dashboard page
│   ├── globals.css        # Global styles
│   └── meetings/
│       └── [id]/
│           └── page.tsx   # Meeting detail page
├── components/            # React components
│   ├── UploadMeeting.tsx # Upload form component
│   ├── MeetingList.tsx   # Meetings table component
│   └── TranscriptViewer.tsx # Transcript display component
├── lib/
│   └── api.ts            # API client and types
└── public/               # Static assets
```

## Features

- Upload meeting audio/video files
- View meeting list with status
- Real-time status updates during transcription
- View detailed transcripts with timestamps
- Delete meetings

## API Integration

The frontend connects to the FastAPI backend running on `http://localhost:8000`.

Configure the API URL in `.env.local`:

```
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```
