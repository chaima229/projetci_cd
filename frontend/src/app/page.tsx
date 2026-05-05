import Link from 'next/link';

export default function Home() {
  return (
    <main className="min-h-screen flex flex-col items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100 px-4">
      <div className="text-center max-w-2xl">
        <div className="mb-6 inline-flex items-center gap-2 bg-blue-100 text-blue-700 px-4 py-2 rounded-full text-sm font-medium">
          AI-Powered Resume Matching
        </div>
        <h1 className="text-5xl font-bold text-gray-900 mb-4">
          Resume <span className="text-blue-600">Ranker</span>
        </h1>
        <p className="text-xl text-gray-600 mb-10">
          Automatically rank CVs against job descriptions using semantic AI matching.
          Save hours of manual screening with explainable, fair rankings.
        </p>
        <div className="flex gap-4 justify-center flex-wrap">
          <Link href="/jobs" className="btn-primary text-base px-6 py-3">
            Browse Jobs
          </Link>
          <Link href="/resumes" className="btn-secondary text-base px-6 py-3">
            Upload CV
          </Link>
        </div>
        <div className="mt-16 grid grid-cols-3 gap-8 text-center">
          {[
            { label: 'CVs Processed', value: '2,400+' },
            { label: 'NDCG@10 Score', value: '0.82' },
            { label: 'Time Saved', value: '90%' },
          ].map((stat) => (
            <div key={stat.label} className="card">
              <div className="text-3xl font-bold text-blue-600">{stat.value}</div>
              <div className="text-sm text-gray-500 mt-1">{stat.label}</div>
            </div>
          ))}
        </div>
      </div>
    </main>
  );
}
