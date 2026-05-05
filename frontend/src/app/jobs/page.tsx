'use client';
import { useQuery } from '@tanstack/react-query';
import { jobsApi } from '@/lib/api';
import Link from 'next/link';
import { Navbar } from '@/components/layout/Navbar';

export default function JobsPage() {
  const { data, isLoading } = useQuery({
    queryKey: ['jobs'],
    queryFn: () => jobsApi.list({ status: 'OPEN' }),
  });

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <main className="max-w-5xl mx-auto px-4 py-8">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1>Job Postings</h1>
            <p className="text-gray-500 text-sm mt-1">{data?.total ?? 0} open positions</p>
          </div>
          <Link href="/jobs/new" className="btn-primary">+ New Job</Link>
        </div>

        {isLoading && (
          <div className="space-y-3">
            {[1, 2, 3].map((i) => (
              <div key={i} className="card animate-pulse h-24 bg-gray-100" />
            ))}
          </div>
        )}

        <div className="space-y-3">
          {data?.items?.map((job: any) => (
            <div key={job.id} className="card hover:border-blue-300 transition-colors">
              <div className="flex items-start justify-between">
                <div>
                  <h2 className="text-lg font-semibold text-gray-900">{job.title}</h2>
                  <p className="text-sm text-gray-500 mt-1">
                    {job.company} · {job.location}
                  </p>
                  <div className="flex flex-wrap gap-1 mt-3">
                    {job.skillsRequired?.slice(0, 5).map((s: string) => (
                      <span key={s} className="badge-blue">{s}</span>
                    ))}
                  </div>
                </div>
                <div className="flex flex-col gap-2 items-end">
                  <span className="badge-green">{job.status}</span>
                  <span className="text-xs text-gray-400">{job._count?.matches ?? 0} candidates</span>
                  <Link href={`/ranking/${job.id}`} className="btn-primary text-xs">
                    View Rankings
                  </Link>
                </div>
              </div>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}
