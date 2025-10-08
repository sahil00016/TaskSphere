from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

from app.api.routes import auth, workflows, tasks, task_retry
from app.core.config import settings

app = FastAPI(
    title="TaskSphere",
    description="A SaaS-grade Workflow Automation and Orchestration Platform",
    version="0.1.0",
)

# Set up CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Set up routing
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(workflows.router, prefix="/workflows", tags=["Workflows"])
app.include_router(tasks.router, prefix="/tasks", tags=["Tasks"])
app.include_router(task_retry.router, prefix="/task-retries", tags=["Task Retries"])

# Set up monitoring
Instrumentator().instrument(app).expose(app)

@app.get("/", tags=["Root"])
def read_root():
    return {"message": "Welcome to TaskSphere API"}

@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)