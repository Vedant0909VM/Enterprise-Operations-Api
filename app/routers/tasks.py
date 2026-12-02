from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Department, Employee, Project, Task
from app.schemas import OperationsOverview, TaskCreate, TaskResponse, TaskUpdate
from app.security import get_current_user, require_admin

router = APIRouter(prefix="/tasks", tags=["Operational Tasks"])


@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    db: Session = Depends(get_db),
    _: Employee = Depends(get_current_user),
):
    project = db.query(Project).filter(Project.id == payload.project_id).first()
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with id {payload.project_id} not found",
        )

    if payload.assigned_to is not None:
        emp = db.query(Employee).filter(Employee.id == payload.assigned_to).first()
        if not emp:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Employee with id {payload.assigned_to} not found",
            )

    task = Task(**payload.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.get("/", response_model=List[TaskResponse])
def list_tasks(
    project_id: Optional[int] = None,
    assigned_to: Optional[int] = None,
    status_filter: Optional[str] = None,
    priority: Optional[str] = None,
    db: Session = Depends(get_db),
    _: Employee = Depends(get_current_user),
):
    query = db.query(Task)
    if project_id is not None:
        query = query.filter(Task.project_id == project_id)
    if assigned_to is not None:
        query = query.filter(Task.assigned_to == assigned_to)
    if status_filter is not None:
        query = query.filter(Task.status == status_filter)
    if priority is not None:
        query = query.filter(Task.priority == priority)
    return query.order_by(Task.id).all()


@router.get("/overview", response_model=OperationsOverview)
def get_operations_overview(
    db: Session = Depends(get_db),
    _: Employee = Depends(get_current_user),
):
    total_departments = db.query(Department).count()
    total_active_employees = (
        db.query(Employee).filter(Employee.is_active.is_(True)).count()
    )
    total_projects = db.query(Project).count()
    active_projects = db.query(Project).filter(Project.status == "active").count()
    total_tasks = db.query(Task).count()
    completed_tasks = db.query(Task).filter(Task.status == "completed").count()
    pending_high_priority_tasks = (
        db.query(Task)
        .filter(
            Task.status != "completed",
            Task.priority.in_(["high", "critical"]),
        )
        .count()
    )

    completion_rate = (
        round((completed_tasks / total_tasks) * 100, 2) if total_tasks > 0 else 0.0
    )

    return OperationsOverview(
        total_departments=total_departments,
        total_active_employees=total_active_employees,
        total_projects=total_projects,
        active_projects=active_projects,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_high_priority_tasks=pending_high_priority_tasks,
        task_completion_rate_pct=completion_rate,
    )


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    _: Employee = Depends(get_current_user),
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )
    return task


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    db: Session = Depends(get_db),
    _: Employee = Depends(get_current_user),
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )

    update_data = payload.model_dump(exclude_unset=True)
    if "assigned_to" in update_data and update_data["assigned_to"] is not None:
        emp = (
            db.query(Employee)
            .filter(Employee.id == update_data["assigned_to"])
            .first()
        )
        if not emp:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Target employee not found",
            )

    for key, value in update_data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    _: Employee = Depends(require_admin),
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )
    db.delete(task)
    db.commit()
    return None