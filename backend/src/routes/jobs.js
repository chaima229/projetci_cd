const express = require('express');
const { body, query, validationResult } = require('express-validator');
const prisma = require('../utils/prisma');
const { authenticate, authorize } = require('../middleware/auth');
const { AppError } = require('../middleware/errorHandler');

const router = express.Router();

// GET /api/v1/jobs/
router.get('/', authenticate, async (req, res) => {
  const { status, page = 1, size = 20 } = req.query;
  const where = status ? { status } : {};
  const skip = (parseInt(page) - 1) * parseInt(size);

  const [items, total] = await Promise.all([
    prisma.job.findMany({
      where,
      skip,
      take: parseInt(size),
      orderBy: { createdAt: 'desc' },
      include: {
        creator: { select: { name: true, email: true } },
        _count: { select: { matches: true } },
      },
    }),
    prisma.job.count({ where }),
  ]);

  res.json({ items, total, page: parseInt(page), size: parseInt(size) });
});

// GET /api/v1/jobs/:id
router.get('/:id', authenticate, async (req, res) => {
  const job = await prisma.job.findUniqueOrThrow({
    where: { id: req.params.id },
    include: {
      creator: { select: { name: true, email: true } },
      _count: { select: { matches: true } },
    },
  });
  res.json(job);
});

// POST /api/v1/jobs/
router.post(
  '/',
  authenticate,
  [
    body('title').notEmpty().trim(),
    body('description').notEmpty().trim(),
    body('skillsRequired').isArray().optional(),
    body('experienceYearsMin').isInt({ min: 0 }).optional(),
  ],
  async (req, res) => {
    const errors = validationResult(req);
    if (!errors.isEmpty()) throw new AppError(errors.array()[0].msg, 400);

    const { title, description, company, location, skillsRequired, experienceYearsMin, experienceYearsMax } = req.body;
    const job = await prisma.job.create({
      data: {
        title,
        description,
        company,
        location,
        skillsRequired: skillsRequired || [],
        experienceYearsMin: experienceYearsMin || 0,
        experienceYearsMax,
        createdBy: req.user.id,
      },
    });
    res.status(201).json(job);
  }
);

// PATCH /api/v1/jobs/:id
router.patch('/:id', authenticate, async (req, res) => {
  const allowed = ['title', 'description', 'company', 'location', 'skillsRequired', 'status', 'experienceYearsMin', 'experienceYearsMax'];
  const data = Object.fromEntries(
    Object.entries(req.body).filter(([k]) => allowed.includes(k))
  );
  const job = await prisma.job.update({ where: { id: req.params.id }, data });
  res.json(job);
});

// DELETE /api/v1/jobs/:id (admin only)
router.delete('/:id', authenticate, authorize('ADMIN'), async (req, res) => {
  await prisma.job.update({ where: { id: req.params.id }, data: { status: 'ARCHIVED' } });
  res.json({ message: 'Job archived' });
});

module.exports = router;
