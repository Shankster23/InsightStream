'use client';

import { useEffect, useState } from 'react';
import { meetingsApi, Meeting } from '@/lib/api';
import UploadMeeting from '@/components/UploadMeeting';
import MeetingList from '@/components/MeetingList';

export default function Home() {
  const [meetings, setMeetings] = useState<Meeting[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchMeetings = async () => {
    try {
      setLoading(true);
      const data = await meetingsApi.listMeetings();
      setMeetings(data.meetings);
      setError(null);
    } catch (err: any) {
      setError('Failed to load meetings');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMeetings();

    // Poll for updates every 10 seconds (only if needed)
    const interval = setInterval(() => {
      fetchMeetings();
    }, 10000);

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
          Meeting Dashboard
        </h1>
        <p className="text-gray-600 dark:text-gray-400">
          Upload and manage your meeting recordings
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-8">
        <div className="lg:col-span-1">
          <UploadMeeting onUploadSuccess={fetchMeetings} />
        </div>
        <div className="lg:col-span-2">
          {loading ? (
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-8 text-center">
              <p className="text-gray-500 dark:text-gray-400">Loading...</p>
            </div>
          ) : error ? (
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-8 text-center">
              <p className="text-red-500">{error}</p>
            </div>
          ) : (
            <div>
              <h2 className="text-xl font-semibold mb-4 text-gray-900 dark:text-white">
                Recent Meetings
              </h2>
              <MeetingList meetings={meetings} />
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
