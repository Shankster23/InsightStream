'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { meetingsApi, MeetingDetail } from '@/lib/api';
import TranscriptViewer from '@/components/TranscriptViewer';
import MeetingQA from '@/components/MeetingQA';

const statusColors = {
  pending: 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-400',
  processing: 'bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-400',
  completed: 'bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400',
  failed: 'bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-400',
};

const statusLabels = {
  pending: 'Pending',
  processing: 'Processing',
  completed: 'Completed',
  failed: 'Failed',
};

function formatDate(dateString: string): string {
  const date = new Date(dateString);
  return date.toLocaleString('en-US', {
    month: 'long',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

function formatDuration(seconds: number | null): string {
  if (!seconds) return 'N/A';
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins}m ${secs}s`;
}

export default function MeetingDetailPage() {
  const params = useParams();
  const router = useRouter();
  const [meeting, setMeeting] = useState<MeetingDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [deleting, setDeleting] = useState(false);

  const meetingId = parseInt(params.id as string);

  const fetchMeeting = async () => {
    try {
      setLoading(true);
      const data = await meetingsApi.getMeeting(meetingId);
      setMeeting(data);
      setError(null);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load meeting');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMeeting();

    // Poll for updates if processing
    const interval = setInterval(() => {
      if (meeting && (meeting.status === 'pending' || meeting.status === 'processing')) {
        fetchMeeting();
      }
    }, 3000);

    return () => clearInterval(interval);
  }, [meetingId, meeting?.status]);

  const handleDelete = async () => {
    if (!confirm('Are you sure you want to delete this meeting?')) {
      return;
    }

    setDeleting(true);
    try {
      await meetingsApi.deleteMeeting(meetingId);
      router.push('/');
    } catch (err: any) {
      alert('Failed to delete meeting');
      setDeleting(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-8 text-center">
          <p className="text-gray-500 dark:text-gray-400">Loading...</p>
        </div>
      </div>
    );
  }

  if (error || !meeting) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-8 text-center">
          <p className="text-red-500">{error || 'Meeting not found'}</p>
          <button
            onClick={() => router.push('/')}
            className="mt-4 text-blue-600 hover:text-blue-800 dark:text-blue-400"
          >
            Back to Dashboard
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="mb-6">
        <button
          onClick={() => router.push('/')}
          className="text-blue-600 hover:text-blue-800 dark:text-blue-400 mb-4 inline-flex items-center"
        >
          ← Back to Dashboard
        </button>

        <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
          <div className="flex justify-between items-start mb-4">
            <div>
              <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
                {meeting.title}
              </h1>
              <div className="flex items-center gap-4 text-sm text-gray-600 dark:text-gray-400">
                <span>File: {meeting.file_name}</span>
                <span>•</span>
                <span>Duration: {formatDuration(meeting.duration)}</span>
                <span>•</span>
                <span>Created: {formatDate(meeting.created_at)}</span>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <span
                className={`px-3 py-1 inline-flex text-sm leading-5 font-semibold rounded-full ${
                  statusColors[meeting.status]
                }`}
              >
                {statusLabels[meeting.status]}
              </span>
              <button
                onClick={handleDelete}
                disabled={deleting}
                className="bg-red-600 hover:bg-red-700 disabled:bg-gray-400 text-white text-sm font-medium py-2 px-4 rounded-md transition-colors"
              >
                {deleting ? 'Deleting...' : 'Delete'}
              </button>
            </div>
          </div>

          {meeting.error_message && (
            <div className="bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-800 rounded-md p-3 mb-4">
              <p className="text-sm text-red-700 dark:text-red-400">
                Error: {meeting.error_message}
              </p>
            </div>
          )}

          {meeting.status === 'processing' && (
            <div className="bg-blue-50 dark:bg-blue-900/30 border border-blue-200 dark:border-blue-800 rounded-md p-3 mb-4">
              <p className="text-sm text-blue-700 dark:text-blue-400">
                Transcription in progress... This may take a few minutes.
              </p>
            </div>
          )}
        </div>
      </div>

      {meeting.status === 'completed' && (
        <div className="space-y-6">
          {meeting.summary && (
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-4">
                Summary
              </h2>
              <p className="text-gray-700 dark:text-gray-300 leading-relaxed">
                {meeting.summary}
              </p>
            </div>
          )}

          <MeetingQA meetingId={meetingId} />

          <div>
            <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-4">
              Transcript
            </h2>
            <TranscriptViewer segments={meeting.transcript_segments} />
          </div>
        </div>
      )}
    </div>
  );
}
