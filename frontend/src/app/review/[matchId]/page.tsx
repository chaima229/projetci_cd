'use client';
import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { reviewsApi } from '@/lib/api';
import { Navbar } from '@/components/layout/Navbar';
import { useRouter } from 'next/navigation';

export default function ReviewPage({ params }: { params: { matchId: string } }) {
  const { matchId } = params;
  const router = useRouter();
  const [decision, setDecision] = useState<'APPROVED' | 'REJECTED' | null>(null);
  const [notes, setNotes] = useState('');

  const reviewMutation = useMutation({
    mutationFn: () => reviewsApi.create({ match_id: matchId, decision: decision!, notes }),
    onSuccess: () => router.back(),
  });

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <main className="max-w-2xl mx-auto px-4 py-8">
        <h1 className="mb-2">Human Review</h1>
        <p className="text-gray-500 text-sm mb-8">Match ID: {matchId}</p>

        <div className="card">
          <h2 className="mb-4">Your Decision</h2>

          <div className="grid grid-cols-2 gap-3 mb-6">
            <button
              onClick={() => setDecision('APPROVED')}
              className={`py-4 rounded-xl border-2 font-semibold transition-all ${
                decision === 'APPROVED'
                  ? 'border-green-500 bg-green-50 text-green-700'
                  : 'border-gray-200 hover:border-green-300'
              }`}
            >
              Approve Candidate
            </button>
            <button
              onClick={() => setDecision('REJECTED')}
              className={`py-4 rounded-xl border-2 font-semibold transition-all ${
                decision === 'REJECTED'
                  ? 'border-red-500 bg-red-50 text-red-700'
                  : 'border-gray-200 hover:border-red-300'
              }`}
            >
              Reject Candidate
            </button>
          </div>

          <div className="mb-6">
            <label className="label">Notes (optional)</label>
            <textarea
              className="input h-28 resize-none"
              placeholder="Explain your decision — this helps improve the AI model..."
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
            />
          </div>

          <div className="p-3 bg-blue-50 text-blue-700 rounded-lg text-sm mb-6">
            Your decision will be saved and can be used as feedback to improve the matching model.
          </div>

          <div className="flex gap-3">
            <button
              onClick={() => reviewMutation.mutate()}
              disabled={!decision || reviewMutation.isPending}
              className="btn-primary flex-1"
            >
              {reviewMutation.isPending ? 'Saving...' : 'Submit Review'}
            </button>
            <button onClick={() => router.back()} className="btn-secondary">
              Cancel
            </button>
          </div>
        </div>
      </main>
    </div>
  );
}
