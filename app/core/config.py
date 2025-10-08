import os
from typing import List, Optional, Dict, Any, Union

from pydantic import validator, AnyHttpUrl, PostgresDsn, Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "TaskSphere"
    API_V1_STR: str = "/api/v1"
    VERSION: str = "0.1.0"
    BUILD_DATE: str = "2025-10-07"  # Current date
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY")  # Required, no default for security
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    ENCRYPTION_KEY: Optional[str] = os.getenv("ENCRYPTION_KEY")  # For encrypting sensitive data
    PASSWORD_RESET_TOKEN_EXPIRE_HOURS: int = 24
    EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS: int = 48
    
    # Database - must be provided via environment variables
    # Format for Supabase: postgresql://postgres:[PASSWORD]@[PROJECT-ID].supabase.co:5432/postgres
    DATABASE_URL: PostgresDsn = os.getenv("DATABASE_URL")
    DATABASE_MAX_CONNECTIONS: int = int(os.getenv("DATABASE_MAX_CONNECTIONS", "20"))
    DATABASE_POOL_SIZE: int = int(os.getenv("DATABASE_POOL_SIZE", "5"))
    DATABASE_POOL_TIMEOUT: int = int(os.getenv("DATABASE_POOL_TIMEOUT", "30"))
    DATABASE_ECHO: bool = os.getenv("DATABASE_ECHO", "False").lower() == "true"
    
    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://redis:6379/0")
    REDIS_TTL: int = 60 * 60 * 24  # 1 day default TTL
    
    # RabbitMQ
    RABBITMQ_URL: str = os.getenv("RABBITMQ_URL")  # Required, no default for security
    RABBITMQ_EXCHANGE: str = os.getenv("RABBITMQ_EXCHANGE", "tasksphere")
    RABBITMQ_QUEUE_PREFIX: str = os.getenv("RABBITMQ_QUEUE_PREFIX", "tasksphere-")
    
    # S3 / MinIO
    S3_BUCKET_NAME: str = os.getenv("S3_BUCKET_NAME", "tasksphere")
    S3_ENDPOINT_URL: Optional[str] = os.getenv("S3_ENDPOINT_URL", None)
    AWS_ACCESS_KEY_ID: str = os.getenv("AWS_ACCESS_KEY_ID")  # Required, no default for security
    AWS_SECRET_ACCESS_KEY: str = os.getenv("AWS_SECRET_ACCESS_KEY")  # Required, no default for security
    AWS_REGION: str = os.getenv("AWS_REGION", "us-east-1")
    
    # Task Execution
    TASK_DEFAULT_TIMEOUT: int = int(os.getenv("TASK_DEFAULT_TIMEOUT", "300"))  # 5 minutes
    TASK_MAX_RETRIES: int = int(os.getenv("TASK_MAX_RETRIES", "3"))
    TASK_RETRY_DELAY: int = int(os.getenv("TASK_RETRY_DELAY", "60"))  # 60 seconds
    TASK_MAX_WORKERS: int = int(os.getenv("TASK_MAX_WORKERS", "10"))
    TASK_RESULT_TTL: int = int(os.getenv("TASK_RESULT_TTL", "86400"))  # 1 day
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = os.getenv("RATE_LIMIT_ENABLED", "True").lower() == "true"
    RATE_LIMIT_DEFAULT: str = os.getenv("RATE_LIMIT_DEFAULT", "100/minute")
    
    # Email
    SMTP_HOST: Optional[str] = os.getenv("SMTP_HOST")
    SMTP_PORT: Optional[int] = int(os.getenv("SMTP_PORT", "587")) if os.getenv("SMTP_PORT") else None
    SMTP_USER: Optional[str] = os.getenv("SMTP_USER")
    SMTP_PASSWORD: Optional[str] = os.getenv("SMTP_PASSWORD")
    EMAILS_FROM_EMAIL: Optional[str] = os.getenv("EMAILS_FROM_EMAIL")
    EMAILS_FROM_NAME: Optional[str] = os.getenv("EMAILS_FROM_NAME")
    
    # Integration Rate Limits (per hour)
    GITHUB_RATE_LIMIT: int = int(os.getenv("GITHUB_RATE_LIMIT", "5000"))
    SLACK_RATE_LIMIT: int = int(os.getenv("SLACK_RATE_LIMIT", "1000"))
    TEAMS_RATE_LIMIT: int = int(os.getenv("TEAMS_RATE_LIMIT", "2000"))
    JIRA_RATE_LIMIT: int = int(os.getenv("JIRA_RATE_LIMIT", "1000"))
    
    # Microsoft Teams Integration Settings
    MS_TEAMS_CLIENT_ID: Optional[str] = os.getenv("MS_TEAMS_CLIENT_ID")
    MS_TEAMS_CLIENT_SECRET: Optional[str] = os.getenv("MS_TEAMS_CLIENT_SECRET")
    MS_TEAMS_TENANT_ID: Optional[str] = os.getenv("MS_TEAMS_TENANT_ID")
    
    # Sentry
    SENTRY_DSN: Optional[str] = os.getenv("SENTRY_DSN")
    SENTRY_ENVIRONMENT: str = os.getenv("SENTRY_ENVIRONMENT", "development")
    SENTRY_TRACES_SAMPLE_RATE: float = float(os.getenv("SENTRY_TRACES_SAMPLE_RATE", "0.1"))
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = os.getenv("LOG_FORMAT", "json")  # json or text
    
    # Environment
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = ENVIRONMENT == "development"
    TESTING: bool = os.getenv("TESTING", "False").lower() == "true"
    
    # Default plans
    DEFAULT_PLAN_LIMITS: Dict[str, Dict[str, Union[int, bool]]] = {
        "free": {
            "max_workflows": 5,
            "max_tasks_per_workflow": 10,
            "max_api_calls_per_day": 1000,
            "max_storage_mb": 100,
            "allow_scheduler": True,
            "allow_integrations": 3,
            "allow_api_keys": 2,
            "allow_webhook": True
        },
        "pro": {
            "max_workflows": 50,
            "max_tasks_per_workflow": 100,
            "max_api_calls_per_day": 10000,
            "max_storage_mb": 1000,
            "allow_scheduler": True,
            "allow_integrations": 10,
            "allow_api_keys": 10,
            "allow_webhook": True
        },
        "enterprise": {
            "max_workflows": -1,  # Unlimited
            "max_tasks_per_workflow": -1,  # Unlimited
            "max_api_calls_per_day": -1,  # Unlimited
            "max_storage_mb": 10000,
            "allow_scheduler": True,
            "allow_integrations": -1,  # Unlimited
            "allow_api_keys": -1,  # Unlimited
            "allow_webhook": True
        }
    }

    class Config:
        env_file = ".env"
        case_sensitive = True

    @validator("SECRET_KEY", pre=True)
    def validate_secret_key(cls, v):
        if not v or len(v) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters long")
        return v

    @validator("DATABASE_URL", pre=True)
    def validate_database_url(cls, v):
        if not v:
            raise ValueError("DATABASE_URL must be provided via environment variables")
        return v
        
    @validator("RABBITMQ_URL", pre=True)
    def validate_rabbitmq_url(cls, v):
        if not v:
            raise ValueError("RABBITMQ_URL must be provided via environment variables")
        return v
        
    @validator("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", pre=True)
    def validate_aws_credentials(cls, v, values, **kwargs):
        if not v:
            raise ValueError(f"{kwargs['field'].name} must be provided via environment variables")
        return v


# Use try-except to provide better error messages about missing environment variables
try:
    settings = Settings()
except Exception as e:
    print(f"ERROR: Configuration error: {e}")
    print("Please ensure all required environment variables are set in .env file or environment")
    import sys
    sys.exit(1)