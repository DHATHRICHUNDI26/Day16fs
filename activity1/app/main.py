
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Task
from app.schemas import TaskCreate, TaskUpdate, TaskResponse


app = FastAPI(title="Tasks API")

# Create database tables
Base.metadata.create_all(bind=engine)


# -----------------------------
# Authentication
# -----------------------------

security = HTTPBearer(auto_error=False)


def verify_token(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> bool:
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    if credentials.credentials != "test-secret":
        raise HTTPException(
            status_code=403,
            detail="Invalid token"
        )

    return True


# -----------------------------
# Mockable LLM function
# -----------------------------

def call_llm(text: str) -> str:
    """Placeholder for an external LLM service."""
    return f"Summary: {text[:100]}"


def get_task_or_404(db: Session, task_id: int) -> Task:
    task = db.query(Task).filter(Task.id == task_id).first()

    if task is None:
        raise HTTPException(
            status_code=404,
            detail="Task not found"
        )

    return task


# -----------------------------
# CREATE TASK
# -----------------------------

@app.post("/tasks", response_model=TaskResponse)
def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db),
    authorized: bool = Depends(verify_token)
) -> TaskResponse:
    new_task = Task(
        title=task.title,
        description=task.description
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


# -----------------------------
# READ ALL TASKS
# -----------------------------

@app.get("/tasks", response_model=list[TaskResponse])
def get_tasks(
    db: Session = Depends(get_db),
    authorized: bool = Depends(verify_token)
) -> list[TaskResponse]:
    return db.query(Task).all()


# -----------------------------
# READ SINGLE TASK
# -----------------------------

@app.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    authorized: bool = Depends(verify_token)
) -> TaskResponse:
    task = get_task_or_404(db, task_id)

    return task


# -----------------------------
# UPDATE TASK
# -----------------------------

@app.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
    authorized: bool = Depends(verify_token)
) -> TaskResponse:
    task = get_task_or_404(db, task_id)

    update_data = task_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)

    return task


# -----------------------------
# DELETE TASK
# -----------------------------

@app.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    authorized: bool = Depends(verify_token)
) -> dict[str, str]:
    task = get_task_or_404(db, task_id)

    db.delete(task)
    db.commit()

    return {"message": "Task deleted successfully"}


# -----------------------------
# SUMMARIZE USING LLM
# -----------------------------

@app.post("/summarize")
def summarize(
    text: str,
    authorized: bool = Depends(verify_token)
) -> dict[str, str]:
    result = call_llm(text)

    return {"summary": result}
