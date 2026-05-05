const express = require('express');
const prisma = require('../utils/prisma');
const { authenticate, authorize } = require('../middleware/auth');

const router = express.Router();

// GET /api/v1/models/ — list model versions
router.get('/', authenticate, async (req, res) => {
  const models = await prisma.modelVersion.findMany({
    orderBy: { createdAt: 'desc' },
  });
  res.json(models);
});

// GET /api/v1/models/production — get current production model
router.get('/production', authenticate, async (req, res) => {
  const model = await prisma.modelVersion.findFirst({
    where: { status: 'PRODUCTION' },
    orderBy: { promotedAt: 'desc' },
  });
  if (!model) return res.status(404).json({ error: 'No production model found' });
  res.json(model);
});

// POST /api/v1/models/ — register new model version (called by CI)
router.post('/', authenticate, authorize('ADMIN', 'DATA_SCIENTIST'), async (req, res) => {
  const { mlflowRunId, modelName, ndcgAt10, mrr, fairnessScore } = req.body;
  const model = await prisma.modelVersion.create({
    data: { mlflowRunId, modelName, ndcgAt10, mrr, fairnessScore, status: 'STAGING' },
  });
  res.status(201).json(model);
});

// PATCH /api/v1/models/:id/promote — promote to production (human gate)
router.patch('/:id/promote', authenticate, authorize('ADMIN', 'DATA_SCIENTIST'), async (req, res) => {
  // Archive current production
  await prisma.modelVersion.updateMany({
    where: { status: 'PRODUCTION' },
    data: { status: 'ARCHIVED' },
  });

  const model = await prisma.modelVersion.update({
    where: { id: req.params.id },
    data: { status: 'PRODUCTION', promotedBy: req.user.id, promotedAt: new Date() },
  });
  res.json({ message: 'Model promoted to production', model });
});

module.exports = router;
