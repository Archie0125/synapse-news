import { readFileSync } from 'node:fs';

export interface ThreadsQueueExport {
  generated_at?: string;
  pending: any[];
  recent_posted: any[];
  stats: { pending_count: number; posted_today: number; total_posted: number };
}

// pipeline/build/threads_publisher.py export_for_site() writes this file on the machine that runs the
// Threads pipeline. It is not committed, so the Vercel build has none. A missing or unreadable export is
// null, not an empty queue: the page must not show "0 pending" for data it could not read.
export function loadThreadsQueue(path: string): ThreadsQueueExport | null {
  let data: any;
  try {
    data = JSON.parse(readFileSync(path, 'utf-8'));
  } catch {
    return null;
  }
  if (!Array.isArray(data?.pending) || typeof data?.stats?.pending_count !== 'number') return null;
  return { ...data, recent_posted: Array.isArray(data.recent_posted) ? data.recent_posted : [] };
}
