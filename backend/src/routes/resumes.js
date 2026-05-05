const express = require('express');
const multer = require('multer');
const path = require('path');
const { v4: uuidv4 } = require('uuid');
const prisma = require('../utils/prisma');
const { authenticate } = require('../middleware/auth');
const { AppError } = require('../middleware/errorHandler');
const mlService = require('../services/mlService');

const router = express.Router();

const storage = multer.diskStorage({
  destination: path.join(__dirname, '../../uploads'),
  filename: (req, file, cb) => cb(null, `${uuidv4()}${path.extname(file.originalname)}`),
});
const upload = multer({
  storage,
  limits: { fileSize: 10 * 1024 * 1024 }, // 10MB
  fileFilter: (req, file, cb) => {
    const allowed = ['.pdf', '.doc', '.docx', '.txt'];
    if (allowed.includes(path.extname(file.originalname).toLowerCase())) {
      cb(null, true);
    } else {
      cb(new AppError('Only PDF, DOC, DOCX, TXT files allowed', 400));
    }
  },
});

// POST /api/v1/resumes/upload
router.post('/upload', authenticate, upload.single('file'), async (req, res) => {
  if (!req.file) throw new AppError('No file uploaded', 400);

  const { candidateName = 'Anonymous' } = req.body;
  const filePath = req.file.path;

  // Extract text + features via ML service
  let extractedData = { skills: [], experience_years: 0, education: 'OTHER' };
  let rawText = '';

  try {
    // Read file content for text extraction
    const fs = require('fs');
    rawText = fs.readFileSync(filePath, 'utf-8').substring(0, 50000);
    extractedData = await mlService.extractFeatures(rawText);
  } catch (e) {
    // ML service unavailable — continue with empty features
    console.warn('ML service unavailable:', e.message);
  }

  const resume = await prisma.resume.create({
    data: {
      candidateName,
      rawText: rawText || `File: ${req.file.originalname}`,
      cleanText: rawText,
      skills: extractedData.skills || [],
      experienceYears: extractedData.experience_years || 0,
      educationLevel: extractedData.education || 'OTHER',
      filePath,
    },
  });

  res.status(201).json({
    id: resume.id,
    candidateName: resume.candidateName,
    skills: resume.skills,
    experienceYears: resume.experienceYears,
    educationLevel: resume.educationLevel,
    createdAt: resume.createdAt,
  });
});

// GET /api/v1/resumes/
router.get('/', authenticate, async (req, res) => {
  const { skill, page = 1, size = 20 } = req.query;
  const where = skill
    ? { skills: { has: skill } }
    : {};

  const [items, total] = await Promise.all([
    prisma.resume.findMany({
      where,
      skip: (parseInt(page) - 1) * parseInt(size),
      take: parseInt(size),
      orderBy: { createdAt: 'desc' },
      select: {
        id: true, candidateName: true, skills: true,
        experienceYears: true, educationLevel: true, createdAt: true,
      },
    }),
    prisma.resume.count({ where }),
  ]);

  res.json({ items, total, page: parseInt(page), size: parseInt(size) });
});

// GET /api/v1/resumes/:id
router.get('/:id', authenticate, async (req, res) => {
  const resume = await prisma.resume.findUniqueOrThrow({
    where: { id: req.params.id },
    select: {
      id: true, candidateName: true, skills: true,
      experienceYears: true, educationLevel: true, createdAt: true,
      matches: { select: { jobId: true, scoreFinal: true, rank: true } },
    },
  });
  res.json(resume);
});

module.exports = router;
