'use client';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { clsx } from 'clsx';

const links = [
  { href: '/jobs', label: 'Jobs' },
  { href: '/resumes', label: 'Resumes' },
  { href: '/review', label: 'Review' },
];

export function Navbar() {
  const pathname = usePathname();
  return (
    <nav className="bg-white border-b border-gray-200 px-6 py-3 flex items-center justify-between">
      <Link href="/" className="text-xl font-bold text-blue-600">
        Resume<span className="text-gray-900">Ranker</span>
      </Link>
      <div className="flex gap-1">
        {links.map((l) => (
          <Link
            key={l.href}
            href={l.href}
            className={clsx(
              'px-4 py-2 rounded-lg text-sm font-medium transition-colors',
              pathname.startsWith(l.href)
                ? 'bg-blue-50 text-blue-700'
                : 'text-gray-600 hover:text-gray-900 hover:bg-gray-50'
            )}
          >
            {l.label}
          </Link>
        ))}
      </div>
      <button
        onClick={() => { localStorage.removeItem('token'); window.location.href = '/auth/login'; }}
        className="btn-secondary text-sm"
      >
        Logout
      </button>
    </nav>
  );
}
