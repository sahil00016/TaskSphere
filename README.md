# TaskSphere

A comprehensive SaaS-grade Workflow Automation and Orchestration Platform with robust retry mechanisms.

<div align="center">
  <img src="https://via.placeholder.com/150/0073e6/FFFFFF?text=TaskSphere" alt="TaskSphere Logo" width="150" height="150">
</div>

## 🌟 Overview

TaskSphere is a powerful, multi-tenant workflow automation backend platform designed for developers and organizations that need reliable, scalable task orchestration. It enables users to create, manage, and monitor automated workflows connecting multiple services and systems. Think of it as a self-hosted alternative to platforms like Zapier, n8n, or Airflow, but with a stronger focus on backend scalability, multi-tenancy, fault tolerance, and developer extensibility.

## ✨ Key Features

- **Multi-Tenant Architecture**
  - Complete isolation between organizations and users
  - Secure data partitioning and access control
  - Customizable workspace settings per tenant

- **Advanced Workflow Builder**
  - Intuitive workflow creation with drag-and-drop (planned UI)
  - Complex workflow orchestration with task dependencies
  - Conditional branching and parallel execution paths
  - Input/output mapping between workflow steps

- **Robust Task Execution Engine**
  - Asynchronous execution via Celery workers
  - Multiple priority queues for critical vs. non-critical tasks
  - Task timeout handling and graceful cancellation
  - Detailed execution tracking and history

- **Sophisticated Retry Mechanism**
  - Configurable retry strategies (exponential, linear, fixed backoff)
  - Random jitter to prevent thundering herd problems
  - Customizable maximum retry counts and delays
  - Retry queue isolation for system stability

- **Flexible Triggering System**
  - HTTP webhook triggers with authentication
  - Cron-based scheduled executions (APScheduler)
  - Event-based triggers (message queue events)
  - Manual triggering via API

- **Comprehensive Monitoring & Logging**
  - Centralized logging with structured data
  - Success/failure tracking with detailed error messages
  - Performance metrics and execution statistics
  - Audit trail for all operations

- **Developer-First Experience**
  - RESTful API for all operations
  - Extensive documentation with Swagger/OpenAPI
  - Streamlined SDK for common programming languages (planned)
  - Local development environment with Docker Compose

- **Enterprise-Ready Infrastructure**
  - Horizontally scalable microservices architecture
  - High availability configuration options
  - Database migration management with Alembic
  - Security best practices (JWT auth, rate limiting, input validation)

## 🧠 System Architecture

```
                     ┌────────────────────────────┐
                     │         Frontend (Future)   │
                     │  React / Flutter Dashboard  │
                     └────────────┬───────────────┘
                                  │
                                  ▼
┌────────────────────┐   ┌────────────────────────────┐
│    API Gateway     │◄──┤     FastAPI Gateway API     │
│ Auth, Rate Limiting │   │  Auth, CRUD, Orchestration  │
└────────────────────┘   └────────────┬───────────────┘
                                      │
                                      ▼
                      ┌───────────────────────────────┐
                      │   RabbitMQ / Redis            │
                      │   Message Broker Queue        │
                      │   (high, default, low, retry) │
                      └────────────┬──────────────────┘
                                   │
┌───────────────────────┬──────────┴─────────────┬───────────────────────────┐
│                       │                        │                           │
▼                       ▼                        ▼                           ▼
┌────────────────────┐  ┌────────────────────┐  ┌──────────────────────┐  ┌────────────────────┐
│ High-Priority      │  │ Default Priority   │  │ Retry Worker         │  │ Scheduler Service   │
│ Workers            │  │ Workers            │  │ Handles task retries │  │ Triggers recurring  │
│ Critical tasks     │  │ Standard tasks     │  │ with backoff         │  │ workflows (cron)    │
└────────────────────┘  └────────────────────┘  └──────────────────────┘  └────────────────────┘
          │                       │                        │                         │
          └───────────────────────┼────────────────────────┼─────────────────────────┘
                                  │
                                  ▼
                     ┌──────────────────────────────┐
                     │ PostgreSQL + Redis Cache     │
                     │ (Workflows, Tasks, Users,    │
                     │  Logs, Retry History)        │
                     └──────────────────────────────┘
```

## ⚙️ Tech Stack

### Core Components

- **Backend Framework**: FastAPI (async Python framework)
- **Worker Engine**: Celery (distributed task queue)
- **Message Broker**: RabbitMQ (message queuing)
- **Cache**: Redis (in-memory data store)
- **Database**: PostgreSQL (relational database)
- **Scheduler**: APScheduler (job scheduling)

### Supporting Technologies

- **Authentication**: JWT + OAuth 2.0
- **Storage**: AWS S3 / MinIO
- **Monitoring**: Prometheus, Grafana, Sentry
- **Logging**: Python JSON Logger
- **Deployment**: Docker, Docker Compose

### API Integrations

- GitHub API
- Slack API
- Microsoft Teams API
- Google Sheets API
- HTTP/Webhook
- Jira API (coming soon)
- (Extensible integration framework)

## 🧪 Local Setup Guide

### Prerequisites

- Docker and Docker Compose
- Git
- Python 3.9+ (for local development)

### Quick Start

#### 1️⃣ Clone the Repository

```bash
git clone https://github.com/sahil00016/TaskSphere.git
cd TaskSphere
```

#### 2️⃣ Configure Environment Variables (IMPORTANT)

Create a `.env` file in the root directory by copying the template:

```bash
cp .env.example .env
```

Then edit the `.env` file to fill in your secure values. At minimum, you must set:

```
# Required security settings
SECRET_KEY=<generate-a-secure-random-string-at-least-32-chars>
ENCRYPTION_KEY=<generate-another-secure-random-string>

# Database connection
DATABASE_URL=postgresql://postgres:<password>@localhost:5432/tasksphere

# For AWS S3 or MinIO
AWS_ACCESS_KEY_ID=<your-access-key>
AWS_SECRET_ACCESS_KEY=<your-secret-key>

# RabbitMQ
RABBITMQ_URL=amqp://<user>:<password>@localhost:5672//
```

For development with Docker Compose, most services have default values, but **production environments must use secure credentials**.

##### 🔐 Generating Secure Keys

```bash
# Generate a secure SECRET_KEY
openssl rand -hex 32

# Generate a secure ENCRYPTION_KEY
openssl rand -hex 24
```

#### 3️⃣ Run with Docker Compose

Start all services using Docker Compose:

```bash
docker-compose up --build
```

This will spin up:
- PostgreSQL database
- Redis cache
- RabbitMQ message broker
- FastAPI application
- Celery workers (high priority, default priority, retry worker)
- Scheduler service
- MinIO object storage

#### 4️⃣ Access the API Documentation

Once all services are running, you can access the interactive API documentation:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Manual Setup (Without Docker)

For local development without Docker:

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up the database:
   ```bash
   alembic upgrade head
   ```

4. Run the FastAPI server:
   ```bash
   uvicorn app.main:app --reload
   ```

5. Run Celery workers (in separate terminals):
   ```bash
   celery -A worker.tasks worker -l info -Q high
   celery -A worker.tasks worker -l info -Q default
   celery -A worker.tasks worker -l info -Q retry
   ```

6. Run the scheduler:
   ```bash
   python -m app.services.scheduler
   ```

## 📚 API Endpoints

### Authentication

| Method | Endpoint        | Description           |
|--------|----------------|-----------------------|
| POST   | /auth/register | Create new user       |
| POST   | /auth/login    | Login and receive JWT |

### Workflows

| Method | Endpoint                  | Description                |
|--------|--------------------------|----------------------------|
| GET    | /workflows/              | List workflows             |
| POST   | /workflows/              | Create workflow            |
| GET    | /workflows/{id}          | View single workflow       |
| PUT    | /workflows/{id}          | Update workflow            |
| DELETE | /workflows/{id}          | Delete workflow            |
| POST   | /workflows/{id}/tasks    | Add a new task             |
| POST   | /trigger/{workflow_id}   | Manually trigger workflow  |

### Tasks & Retries

| Method | Endpoint                           | Description                |
|--------|-----------------------------------|----------------------------|
| GET    | /workflows/{id}/tasks             | List tasks in workflow     |
| GET    | /workflows/{id}/tasks/{task_id}   | View single task           |
| PUT    | /workflows/{id}/tasks/{task_id}   | Update task                |
| DELETE | /workflows/{id}/tasks/{task_id}   | Delete task                |
| POST   | /{workflow_id}/{task_id}/retry    | Manually retry task        |
| GET    | /{workflow_id}/{task_id}/retry-history | Get task retry history  |

### Monitoring

| Method | Endpoint                    | Description                 |
|--------|-----------------------------|----------------------------|
| GET    | /logs/{workflow_id}         | Get workflow execution logs |
| GET    | /metrics                    | Prometheus metrics endpoint |
| GET    | /health                     | Health check endpoint       |

## 🧩 Task Retry Mechanism

TaskSphere implements a sophisticated task retry mechanism with configurable backoff strategies:

### Retry Strategies

- **Fixed Backoff**: Consistent delay between retry attempts
- **Linear Backoff**: Delay increases linearly with each attempt
- **Exponential Backoff**: Delay doubles with each retry (default)

### Retry Configuration (per task)

- `max_retries`: Maximum number of retry attempts (default: 3)
- `retry_delay`: Base delay in seconds between retries (default: 60)
- `retry_strategy`: Backoff algorithm to use (default: EXPONENTIAL)
- `retry_max_delay`: Maximum delay cap in seconds (default: 3600)
- `retry_jitter`: Random variation to prevent thundering herd (default: true)

### Retry Process

1. Task execution fails
2. System checks if retries < max_retries
3. RetryCalculator computes next retry time based on strategy
4. Task status updated to RETRY and scheduled
5. Dedicated retry workers process the retry queue
6. Task execution resumed with original parameters
7. Comprehensive retry history maintained

## 🧠 Workflow Examples

### Simple HTTP Request Workflow

```json
{
  "name": "Daily API Health Check",
  "description": "Check if our API is healthy and send notification",
  "tasks": [
    {
      "name": "Fetch API Status",
      "type": "api_call",
      "config": {
        "url": "https://api.example.com/health",
        "method": "GET",
        "retry_strategy": "exponential",
        "max_retries": 5
      },
      "order_index": 1
    },
    {
      "name": "Send Slack Notification",
      "type": "slack",
      "config": {
        "webhook_url": "https://hooks.slack.com/...",
        "message": "API Status: {{tasks.0.response.status}}"
      },
      "order_index": 2
    }
  ],
  "schedule": "0 9 * * *"
}
```

### Microsoft Teams Task Creation

```json
{
  "name": "Weekly Project Tasks",
  "description": "Create weekly project tasks in Microsoft Teams",
  "tasks": [
    {
      "name": "Create Sprint Planning Task",
      "type": "teams",
      "config": {
        "action": "create_task",
        "group_id": "team-group-id",
        "planner_id": "planner-id",
        "task_title": "Sprint Planning - Week {{current_week}}",
        "task_description": "Prepare for sprint planning meeting on Monday"
      },
      "order_index": 1
    },
    {
      "name": "Send Teams Notification",
      "type": "teams",
      "config": {
        "action": "send_message",
        "channel_id": "channel-id",
        "message": "Sprint planning task created for week {{current_week}}"
      },
      "order_index": 2
    }
  ],
  "schedule": "0 9 * * MON"
}
```

### GitHub Issue Tracker

```json
{
  "name": "GitHub Issue Tracker",
  "description": "Track new issues and log to Google Sheet",
  "tasks": [
    {
      "name": "Fetch New GitHub Issues",
      "type": "github",
      "config": {
        "repo": "organization/repository",
        "action": "list_issues",
        "params": {"state": "open", "since": "{{last_run}}"}
      },
      "order_index": 1
    },
    {
      "name": "Add Issues to Sheet",
      "type": "google_sheets",
      "config": {
        "spreadsheet_id": "1x2y3z...",
        "sheet_name": "Issues",
        "operation": "append_rows",
        "data": "{{tasks.0.response.data}}"
      },
      "order_index": 2
    }
  ],
  "schedule": "*/30 * * * *"
}
```

## 🛠️ Development

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_retry.py

# Run with coverage
pytest --cov=app tests/
```

### 🔒 Security Best Practices

1. **Environment Variables**
   - Never commit `.env` files to version control
   - Use the provided `.env.example` as a template
   - For production, use a secure vault solution (AWS Secrets Manager, HashiCorp Vault)

2. **Credentials Rotation**
   - Regularly rotate all passwords, tokens, and API keys
   - Use separate credentials for development, staging, and production

3. **Secrets Management**
   - Store all passwords, API keys, and secrets as environment variables
   - For Docker deployments, use Docker secrets or environment files
   - For Kubernetes, use K8s secrets

4. **Database Security**
   - Use strong passwords for database access
   - Limit database user permissions following the principle of least privilege
   - Enable SSL for database connections in production

5. **API Security**
   - Use rate limiting to prevent abuse
   - Implement proper authentication and authorization
   - Validate all inputs and sanitize outputs

### Code Style

TaskSphere uses:
- Black for code formatting
- Flake8 for linting
- isort for import sorting
- mypy for type checking

Run formatting checks:

```bash
black --check app/
flake8 app/
isort --check app/
mypy app/
```

### Creating Database Migrations

```bash
# Generate migration after model changes
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📜 License

TaskSphere is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📬 Contact

For any questions or inquiries, please open an issue on GitHub.

---

Built with ❤️ for developers who need reliable workflow automation