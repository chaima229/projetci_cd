require('dotenv').config();
require('express-async-errors');

const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const morgan = require('morgan');
const rateLimit = require('express-rate-limit');
const path = require('path');

const logger = require('./utils/logger');
const { errorHandler } = require('./middleware/errorHandler');
const authRoutes = require('./routes/auth');
const jobRoutes = require('./routes/jobs');
const resumeRoutes = require('./routes/resumes');
const matchingRoutes = require('./routes/matching');
const reviewRoutes = require('./routes/reviews');
const modelRoutes = require('./routes/models');

const app = express();
const PORT = process.env.PORT || 4000;

// Security & parsing
app.use(helmet());
app.use(cors({ origin: process.env.FRONTEND_URL || 'http://localhost:3000', credentials: true }));
app.use(express.json({ limit: '10mb' }));
app.use(express.urlencoded({ extended: true }));
app.use(morgan('combined', { stream: { write: (msg) => logger.info(msg.trim()) } }));

// Rate limiting
app.use('/api/', rateLimit({ windowMs: 60_000, max: 100, message: 'Too many requests' }));

// Static uploads
app.use('/uploads', express.static(path.join(__dirname, '../uploads')));

// Health check
app.get('/health', (req, res) => res.json({ status: 'ok', version: '1.0.0' }));

// API routes
app.use('/api/v1/auth', authRoutes);
app.use('/api/v1/jobs', jobRoutes);
app.use('/api/v1/resumes', resumeRoutes);
app.use('/api/v1/matching', matchingRoutes);
app.use('/api/v1/reviews', reviewRoutes);
app.use('/api/v1/models', modelRoutes);

// 404
app.use((req, res) => res.status(404).json({ error: 'Route not found' }));

// Error handler (must be last)
app.use(errorHandler);

app.listen(PORT, () => {
  logger.info(`Resume Ranker API running on port ${PORT}`);
  logger.info(`ML Service: ${process.env.ML_SERVICE_URL || 'http://localhost:8001'}`);
});

module.exports = app;
