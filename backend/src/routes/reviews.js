const express = require('express');
const { body, validationResult } = require('express-validator');
const prisma = require('../utils/prisma');
const { authenticate } = require('../middleware/auth');
const { AppError } = require('../middleware/errorHandler');

const router = express.Router();

// POST /api/v1/reviews/ — submit review
router.post(
  '/',
  authenticate,
  [
    body('match_id').notEmpty(),
    body('decision').isIn(['APPROVED', 'REJECTED', 'PENDING']),
  ],
  async (req, res) => {
    const errors = validationResult(req);
    if (!errors.isEmpty()) throw new AppError(errors.array()[0].msg, 400);

    const { match_id, decision, notes } = req.body;

    const review = await prisma.review.create({
      data: {
        matchId: match_id,
        reviewerId: req.user.id,
        decision,
        notes,
      },
      include: {
        match: { include: { resume: { select: { candidateName: true } } } },
        reviewer: { select: { name: true } },
      },
    });
    res.status(201).json(review);
  }
);

// GET /api/v1/reviews/ — list reviews
router.get('/', authenticate, async (req, res) => {
  const { job_id, decision, page = 1, size = 20 } = req.query;
  const where = {};
  if (decision) where.decision = decision;
  if (job_id) where.match = { jobId: job_id };

  const [items, total] = await Promise.all([
    prisma.review.findMany({
      where,
      skip: (parseInt(page) - 1) * parseInt(size),
      take: parseInt(size),
      orderBy: { createdAt: 'desc' },
      include: {
        match: {
          include: { resume: { select: { candidateName: true, skills: true } } },
        },
        reviewer: { select: { name: true } },
      },
    }),
    prisma.review.count({ where }),
  ]);

  res.json({ items, total, page: parseInt(page), size: parseInt(size) });
});

// POST /api/v1/reviews/:reviewId/feedback — inject feedback for retraining
router.post('/:reviewId/feedback', authenticate, async (req, res) => {
  const { label, reason } = req.body;
  if (!['RELEVANT', 'NOT_RELEVANT'].includes(label)) {
    throw new AppError('label must be RELEVANT or NOT_RELEVANT', 400);
  }

  const review = await prisma.review.findUniqueOrThrow({
    where: { id: req.params.reviewId },
  });

  const feedback = await prisma.feedback.create({
    data: {
      reviewId: review.id,
      matchId: review.matchId,
      label,
      reason,
    },
  });
  res.status(201).json({ ...feedback, message: 'Feedback saved for next training cycle.' });
});

module.exports = router;
