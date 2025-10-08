# TaskSphere

A SaaS-grade Workflow Automation and Orchestration Platform

## Overview

TaskSphere is a multi-tenant workflow automation backend platform that enables users and organizations to create, manage, and monitor automated workflows connecting multiple services. Think of it as a self-hosted alternative to tools like Zapier or n8n, but focused on backend scalability, multi-tenancy, and developer extensibility.

## 🌟 Key Features

- **Multi-Tenant Architecture** - Each organization and user has isolated data
- **Workflow Builder** - Create workflows composed of multiple tasks
- **Async Execution Engine** - Tasks execute via Celery workers
- **Retry Logic** - Configurable exponential backoff for failures
- **Event Triggers** - Workflows triggered by HTTP or scheduled events
- **Scheduling** - Supports cron-like jobs (APScheduler)
- **Monitoring & Logs** - Centralized logging with success/failure tracking
- **API-First Design** - RESTful API for all operations
- **Scalable Microservices** - Horizontally scalable components

## 🧠 System Architecture

```
                     ┌────────────────────────────┐
                     │         Frontend (Future)   │
                     │  React / Flutter Dashboard  │
                     └────────────┬───────────────┘
                                  │
                                  ▼
                     ┌────────────────────────────┐
                     │     FastAPI Gateway API     │
                     │  Auth, CRUD, Orchestration  │
                     └────────────┬───────────────┘
                                  │
                                  ▼
                      ┌───────────────────────┐
                      │   RabbitMQ / Redis    │
                      │  Message Broker Queue │
                      └────────────┬──────────┘
                                   │
        ┌──────────────────────────┴──────────────────────────┐
        │                                                     │
        ▼                                                     ▼
┌────────────────────┐                           ┌──────────────────────┐
│ Workflow Worker(s) │                           │ Scheduler Service    │
│ Executes async jobs │                           │ Triggers recurring   │
│ Celery + Redis      │                           │ workflows (cron)     │
└────────────────────┘                           └──────────────────────┘

              ▼
     ┌──────────────────────────────┐
     │ PostgreSQL + Redis Cache     │
     │ (Workflows, Tasks, Users, Logs) │
     └──────────────────────────────┘
```

## ⚙️ Tech Stack

- **Backend Framework**: FastAPI
- **Worker Engine**: Celery
- **Message Broker**: RabbitMQ
- **Cache**: Redis
- **Database**: PostgreSQL
- **Scheduler**: APScheduler
- **Auth**: JWT + OAuth 2.0
- **Storage**: AWS S3 / MinIO
- **Monitoring**: Prometheus, Grafana, Sentry
- **Deployment**: Docker, Docker Compose

## 🧪 Local Setup Guide

### 1️⃣ Clone the Repo

```bash
git clone https://github.com/yourusername/tasksphere.git
cd tasksphere
```

### 2️⃣ Setup Environment Variables

Create a `.env` file:

```
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/tasksphere
REDIS_URL=redis://localhost:6379/0
RABBITMQ_URL=amqp://guest:guest@localhost:5672//
JWT_SECRET=your_jwt_secret
```

### 3️⃣ Run with Docker

```bash
docker-compose up --build
```

This will spin up:

- PostgreSQL
- Redis
- RabbitMQ
- FastAPI app
- Celery worker

### 4️⃣ Access the API Docs

Once running, visit:
http://localhost:8000/docs

Auto-generated Swagger UI from FastAPI.

## API Endpoints

| Method | Endpoint              | Description                |
|--------|----------------------|----------------------------|
| POST   | /auth/register       | Create new user            |
| POST   | /auth/login          | Login and receive JWT      |
| GET    | /workflows/          | List workflows             |
| POST   | /workflows/          | Create workflow            |
| GET    | /workflows/{id}      | View single workflow       |
| POST   | /workflows/{id}/tasks | Add a new task             |
| POST   | /trigger/{workflow_id} | Manually trigger workflow  |
| GET    | /logs/{workflow_id}  | Get workflow logs          |

## License

MIT License © 2025