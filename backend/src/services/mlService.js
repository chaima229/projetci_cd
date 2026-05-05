const axios = require('axios');
const logger = require('../utils/logger');

const ML_URL = process.env.ML_SERVICE_URL || 'http://localhost:8001';

const client = axios.create({
  baseURL: ML_URL,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

async function rank({ job_text, resumes, model, top_k }) {
  try {
    const { data } = await client.post('/rank', { job_text, resumes, model, top_k });
    return data;
  } catch (err) {
    logger.error(`ML /rank failed: ${err.message}`);
    // Fallback: return resumes in original order with score 0
    return {
      results: resumes.slice(0, top_k).map((r, i) => ({
        rank: i + 1,
        resume_id: r.id,
        score: 0,
        skills_matched: [],
        skills_missing: [],
        model_used: 'fallback',
      })),
    };
  }
}

async function extractFeatures(text) {
  try {
    const { data } = await client.post('/extract', { text });
    return data;
  } catch (err) {
    logger.error(`ML /extract failed: ${err.message}`);
    return { skills: [], experience_years: 0, education: 'OTHER' };
  }
}

async function healthCheck() {
  try {
    const { data } = await client.get('/health');
    return data.status === 'ok';
  } catch {
    return false;
  }
}

module.exports = { rank, extractFeatures, healthCheck };
