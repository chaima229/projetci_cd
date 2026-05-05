const { PrismaClient } = require('@prisma/client');
const bcrypt = require('bcryptjs');

const prisma = new PrismaClient();

async function main() {
  console.log('Seeding database...');

  // Create admin user
  const adminPassword = await bcrypt.hash('admin123', 10);
  const admin = await prisma.user.upsert({
    where: { email: 'admin@resume-ranker.com' },
    update: {},
    create: {
      email: 'admin@resume-ranker.com',
      password: adminPassword,
      name: 'Admin User',
      role: 'ADMIN',
    },
  });

  // Create recruiter
  const recruiterPassword = await bcrypt.hash('recruiter123', 10);
  const recruiter = await prisma.user.upsert({
    where: { email: 'recruiter@resume-ranker.com' },
    update: {},
    create: {
      email: 'recruiter@resume-ranker.com',
      password: recruiterPassword,
      name: 'HR Recruiter',
      role: 'RECRUITER',
    },
  });

  // Create sample jobs
  const jobs = [
    {
      title: 'Senior Python Developer',
      description:
        'We are looking for an experienced Python developer to join our backend team. ' +
        'You will work on FastAPI microservices, PostgreSQL databases, and Docker deployments. ' +
        'Experience with CI/CD pipelines and agile methodologies is required.',
      company: 'TechCorp',
      location: 'Paris / Remote',
      skillsRequired: ['Python', 'FastAPI', 'PostgreSQL', 'Docker', 'CI/CD'],
      experienceYearsMin: 3,
      experienceYearsMax: 7,
      createdBy: recruiter.id,
    },
    {
      title: 'Data Scientist — NLP',
      description:
        'Join our AI team to build NLP models for document analysis. ' +
        'You will work with transformers, spaCy, and large-scale text datasets. ' +
        'MLflow for experiment tracking and DVC for data versioning are daily tools.',
      company: 'DataLabs',
      location: 'Lyon',
      skillsRequired: ['Python', 'NLP', 'transformers', 'spaCy', 'MLflow', 'scikit-learn'],
      experienceYearsMin: 2,
      experienceYearsMax: 5,
      createdBy: recruiter.id,
    },
    {
      title: 'DevOps Engineer',
      description:
        'We need a DevOps engineer to manage our Kubernetes clusters on AWS. ' +
        'Terraform for infrastructure, GitHub Actions for CI/CD, Prometheus + Grafana for monitoring.',
      company: 'CloudOps',
      location: 'Remote',
      skillsRequired: ['Kubernetes', 'Docker', 'AWS', 'Terraform', 'GitHub Actions'],
      experienceYearsMin: 3,
      createdBy: admin.id,
    },
  ];

  for (const job of jobs) {
    await prisma.job.upsert({
      where: { id: '00000000-0000-0000-0000-000000000001' },
      update: {},
      create: job,
    }).catch(() => prisma.job.create({ data: job }));
  }

  // Seed model version
  await prisma.modelVersion.upsert({
    where: { mlflowRunId: 'seed-run-001' },
    update: {},
    create: {
      mlflowRunId: 'seed-run-001',
      modelName: 'sbert_v1',
      ndcgAt10: 0.76,
      mrr: 0.71,
      fairnessScore: 0.03,
      status: 'PRODUCTION',
    },
  });

  console.log('✅ Seed complete');
  console.log('   Admin: admin@resume-ranker.com / admin123');
  console.log('   Recruiter: recruiter@resume-ranker.com / recruiter123');
}

main()
  .catch(console.error)
  .finally(() => prisma.$disconnect());
