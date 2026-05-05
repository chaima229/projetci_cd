'use client';
import { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { resumesApi } from '@/lib/api';
import { Navbar } from '@/components/layout/Navbar';

export default function ResumesPage() {
  const [candidateName, setCandidateName] = useState('');
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ['resumes'],
    queryFn: () => resumesApi.list(),
  });

  const uploadMutation = useMutation({
    mutationFn: ({ file, name }: { file: File; name: string }) =>
      resumesApi.upload(file, name),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['resumes'] });
      setCandidateName('');
    },
  });

  const onDrop = useCallback(
    (files: File[]) => {
      if (!files[0]) return;
      if (!candidateName.trim()) { alert('Please enter candidate name first'); return; }
      uploadMutation.mutate({ file: files[0], name: candidateName });
    },
    [candidateName, uploadMutation]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop, accept: { 'application/pdf': ['.pdf'], 'text/plain': ['.txt'] }, maxFiles: 1,
  });

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <main className="max-w-5xl mx-auto px-4 py-8">
        <h1 className="mb-6">Resumes</h1>

        {/* Upload */}
        <div className="card mb-8">
          <h2 className="mb-4">Upload CV</h2>
          <div className="mb-4">
            <label className="label">Candidate Name</label>
            <input
              className="input"
              placeholder="John Doe"
              value={candidateName}
              onChange={(e) => setCandidateName(e.target.value)}
            />
          </div>
          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-colors ${
              isDragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300 hover:border-blue-400'
            }`}
          >
            <input {...getInputProps()} />
            {uploadMutation.isPending ? (
              <p className="text-blue-600">Uploading & extracting features...</p>
            ) : (
              <div>
                <p className="text-gray-500">Drag & drop a PDF/TXT, or click to browse</p>
                <p className="text-xs text-gray-400 mt-1">Max 10MB · PDF, TXT supported</p>
              </div>
            )}
          </div>
          {uploadMutation.isSuccess && (
            <div className="mt-3 p-3 bg-green-50 text-green-700 rounded-lg text-sm">
              CV uploaded! Skills detected: {uploadMutation.data?.skills?.join(', ') || 'none'}
            </div>
          )}
        </div>

        {/* List */}
        <div className="flex items-center justify-between mb-4">
          <h2>All Resumes ({data?.total ?? 0})</h2>
        </div>
        {isLoading && <div className="text-center text-gray-400 py-8">Loading...</div>}
        <div className="space-y-3">
          {data?.items?.map((r: any) => (
            <div key={r.id} className="card flex items-center justify-between">
              <div>
                <p className="font-medium">{r.candidateName}</p>
                <p className="text-sm text-gray-500">
                  {r.experienceYears}y exp · {r.educationLevel}
                </p>
                <div className="flex flex-wrap gap-1 mt-2">
                  {r.skills?.slice(0, 6).map((s: string) => (
                    <span key={s} className="badge-blue">{s}</span>
                  ))}
                </div>
              </div>
              <span className="text-xs text-gray-400">
                {new Date(r.createdAt).toLocaleDateString()}
              </span>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}
