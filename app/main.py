from fastapi import FastAPI
from app.database import Base, engine
from app.routers import auth, departments, employees, projects, tasks

# Ensure ORM models are bound to MySQL metadata
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Enterprise Operations API",
    description="RESTful backend for managing departments, employees, projects, and operational tasks.",
    version="1.0.0",
)

API_PREFIX = "/api/v1"
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(departments.router, prefix=API_PREFIX)
app.include_router(employees.router, prefix=API_PREFIX)
app.include_router(projects.router, prefix=API_PREFIX)
app.include_router(tasks.router, prefix=API_PREFIX)


@app.get("/", tags=["Health"])
def health_check():
    return {
        "status": "operational",
        "service": "Enterprise Operations API",
        "docs_url": "/docs",
    }