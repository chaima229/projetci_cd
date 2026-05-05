const request = require('supertest');
const app = require('../server');
const prisma = require('../utils/prisma');

let token;
let jobId;

beforeAll(async () => {
  const res = await request(app)
    .post('/api/v1/auth/token')
    .send({ email: 'admin@resume-ranker.com', password: 'admin123' });
  token = res.body.access_token;
});

afterAll(async () => {
  await prisma.$disconnect();
});

describe('Jobs API', () => {
  test('POST /api/v1/jobs — create job', async () => {
    const res = await request(app)
      .post('/api/v1/jobs/')
      .set('Authorization', `Bearer ${token}`)
      .send({
        title: 'Test Job',
        description: 'Test description for a backend developer position.',
        skillsRequired: ['Node.js', 'PostgreSQL'],
        experienceYearsMin: 2,
      });
    expect(res.status).toBe(201);
    expect(res.body.title).toBe('Test Job');
    jobId = res.body.id;
  });

  test('GET /api/v1/jobs — list jobs', async () => {
    const res = await request(app)
      .get('/api/v1/jobs/')
      .set('Authorization', `Bearer ${token}`);
    expect(res.status).toBe(200);
    expect(res.body.items).toBeInstanceOf(Array);
    expect(res.body.total).toBeGreaterThan(0);
  });

  test('GET /api/v1/jobs/:id — get job', async () => {
    const res = await request(app)
      .get(`/api/v1/jobs/${jobId}`)
      .set('Authorization', `Bearer ${token}`);
    expect(res.status).toBe(200);
    expect(res.body.id).toBe(jobId);
  });

  test('GET /api/v1/jobs — requires auth', async () => {
    const res = await request(app).get('/api/v1/jobs/');
    expect(res.status).toBe(401);
  });
});
