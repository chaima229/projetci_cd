'use client';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { matchingApi, jobsApi } from '@/lib/api';
import { Navbar } from '@/components/layout/Navbar';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import Link from 'next/link';

export default function RankingPage({ params }: { params: { jobId: string } }) {
  const { jobId } = params;
  const qc = useQueryClient();

  const { data: job } = useQuery({
    queryKey: ['job', jobId],
    queryFn: () => jobsApi.get(jobId),
  });

  const { data: results, isLoading } = useQuery({
    queryKey: ['results', jobId],
    queryFn: () => matchingApi.results(jobId, { top_k: 20 }),
  });

  const runMutation = useMutation({
    mutationFn: (model: string) => matchingApi.run(jobId, { model, top_k: 20 }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['results', jobId] }),
  });

  const chartData = results?.results?.slice(0, 10).map((r: any) => ({
    name: r.candidate_name?.split(' ')[0] || `#${r.rank}`,
    score: Math.round(r.score_final * 100),
  }));

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <main className="max-w-6xl mx-auto px-4 py-8">
        {/* Header */}
        <div className="flex items-start justify-between mb-6">
          <div>
            <p className="text-sm text-gray-500 mb-1">Rankings for</p>
            <h1>{job?.title}</h1>
            <p className="text-sm text-gray-500">{job?.company} · {job?.location}</p>
          </div>
          <div className="flex gap-2">
            {['tfidf', 'sbert', 'cross_encoder'].map((m) => (
              <button
                key={m}
                onClick={() => runMutation.mutate(m)}
                disabled={runMutation.isPending}
                className="btn-secondary text-xs"
              >
                {runMutation.isPending ? '...' : `Run ${m}`}
              </button>
            ))}
          </div>
        </div>

        {/* Score chart */}
        {chartData?.length > 0 && (
          <div className="card mb-6">
            <h2 className="mb-4">Top 10 Scores</h2>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis domain={[0, 100]} />
                <Tooltip formatter={(v) => `${v}%`} />
                <Bar dataKey="score" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}

        {/* Ranking table */}
        {isLoading && <div className="text-center py-12 text-gray-400">Loading rankings...</div>}
        {!isLoading && !results?.results?.length && (
          <div className="card text-center py-12 text-gray-400">
            No results yet. Click "Run" to start matching.
          </div>
        )}

        <div className="space-y-3">
          {results?.results?.map((r: any) => (
            <div key={r.match_id} className="card flex items-center gap-4">
              {/* Rank badge */}
              <div className={`w-10 h-10 rounded-full flex items-center justify-center font-bold text-sm flex-shrink-0 ${
                r.rank === 1 ? 'bg-yellow-100 text-yellow-700' :
                r.rank === 2 ? 'bg-gray-100 text-gray-600' :
                r.rank === 3 ? 'bg-orange-100 text-orange-600' :
                'bg-blue-50 text-blue-600'
              }`}>
                #{r.rank}
              </div>

              <div className="flex-1 min-w-0">
                <p className="font-semibold">{r.candidate_name}</p>
                <div className="flex flex-wrap gap-1 mt-1">
                  {r.skills_matched?.map((s: string) => (
                    <span key={s} className="badge-green">{s}</span>
                  ))}
                  {r.skills_missing?.slice(0, 2).map((s: string) => (
                    <span key={s} className="badge-red">{s}</span>
                  ))}
                </div>
              </div>

              {/* Score */}
              <div className="text-right flex-shrink-0">
                <div className="text-2xl font-bold text-blue-600">
                  {Math.round(r.score_final * 100)}%
                </div>
                <div className="w-24 bg-gray-200 rounded-full h-1.5 mt-1">
                  <div className="bg-blue-500 h-1.5 rounded-full" style={{ width: `${r.score_final * 100}%` }} />
                </div>
              </div>

              {/* Review link */}
              <Link href={`/review/${r.match_id}`} className="btn-secondary text-xs flex-shrink-0">
                Review
              </Link>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}
