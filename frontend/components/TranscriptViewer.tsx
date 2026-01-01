'use client';

import { TranscriptSegment } from '@/lib/api';

interface TranscriptViewerProps {
  segments: TranscriptSegment[];
}

function formatTime(seconds: number): string {
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${mins}:${secs.toString().padStart(2, '0')}`;
}

export default function TranscriptViewer({ segments }: TranscriptViewerProps) {
  if (segments.length === 0) {
    return (
      <div className="bg-gray-50 dark:bg-gray-900 rounded-lg p-8 text-center">
        <p className="text-gray-500 dark:text-gray-400">
          No transcript available yet.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {segments.map((segment) => (
        <div
          key={segment.id}
          className="bg-white dark:bg-gray-800 rounded-lg p-4 shadow-sm hover:shadow-md transition-shadow"
        >
          <div className="flex items-start gap-4">
            <div className="flex-shrink-0">
              <span className="inline-block bg-blue-100 dark:bg-blue-900/30 text-blue-800 dark:text-blue-400 text-xs font-medium px-2.5 py-1 rounded">
                {formatTime(segment.start_time)}
              </span>
            </div>
            <div className="flex-1">
              <p className="text-gray-900 dark:text-gray-100 leading-relaxed">
                {segment.text}
              </p>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}
