const express = require('express');
const prisma = require('../utils/prisma');
const { authenticate } = require('../middleware/auth');
const { AppError } = require('../middleware/errorHandler');
const mlService = require('../services/mlService');

const router = express.Router();

// POST /api/v1/matching/:jobId — run matching
router.post('/:jobId', authenticate, async (req, res) => {
  const { jobId } = req.params;
  const { resume_ids, model = 'cross_encoder', top_k = 10 } = req.body;

  // Load job
  const job = await prisma.job.findUniqueOrThrow({ where: { id: jobId } });

  // Load resumes
  const where = resume_ids?.length
    ? { id: { in: resume_ids } }
    : {};
  const resumes = await prisma.resume.findMany({
    where,
    select: { id: true, rawText: true, cleanText: true, skills: true },
  });

  if (!resumes.length) throw new AppError('No resumes found', 404);

  // Call ML microservice
  const jobText = `${job.title}\n${job.description}\nSkills: ${job.skillsRequired.join(', ')}`;
  const mlResults = await mlService.rank({
    job_text: jobText,
    resumes: resumes.map((r) => ({
      id: r.id,
      text: r.cleanText || r.rawText,
      skills: r.skills,
    })),
    model,
    top_k,
  });

  // Get current production model version
  const modelVersion = await prisma.modelVersion.findFirst({
    where: { status: 'PRODUCTION' },
    orderBy: { createdAt: 'desc' },
  });

  // Persist matches
  const matchData = mlResults.results.map((r) => ({
    jobId,
    resumeId: r.resume_id,
    scoreFinal: r.score,
    rank: r.rank,
    modelVersionId: modelVersion?.id,
    skillsMatched: r.skills_matched || [],
    skillsMissing: r.skills_missing || [],
    explanation: { model_used: r.model_used },
  }));

  // Upsert matches
  await prisma.$transaction(
    matchData.map((m) =>
      prisma.match.upsert({
        where: { jobId_resumeId: { jobId: m.jobId, resumeId: m.resumeId } },
        update: { scoreFinal: m.scoreFinal, rank: m.rank, skillsMatched: m.skillsMatched, skillsMissing: m.skillsMissing },
        create: m,
      })
    )
  );

  res.status(202).json({
    job_id: jobId,
    model,
    total_candidates: resumes.length,
    results: mlResults.results,
  });
});

// GET /api/v1/matching/:jobId/results
router.get('/:jobId/results', authenticate, async (req, res) => {
  const { jobId } = req.params;
  const { top_k = 20, min_score = 0 } = req.query;

  const matches = await prisma.match.findMany({
    where: {
      jobId,
      scoreFinal: { gte: parseFloat(min_score) },
    },
    orderBy: { rank: 'asc' },
    take: parseInt(top_k),
    include: {
      resume: { select: { candidateName: true, skills: true, experienceYears: true } },
      modelVersion: { select: { modelName: true, ndcgAt10: true } },
    },
  });

  res.json({
    job_id: jobId,
    results: matches.map((m) => ({
      rank: m.rank,
      match_id: m.id,
      resume_id: m.resumeId,
      candidate_name: m.resume.candidateName,
      score_final: m.scoreFinal,
      skills_matched: m.skillsMatched,
      skills_missing: m.skillsMissing,
      model_version: m.modelVersion?.modelName,
    })),
    total: matches.length,
  });
});

module.exports = router;
