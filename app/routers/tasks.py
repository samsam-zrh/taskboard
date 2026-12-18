from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path

from app.schemas import Task, TaskCreate, TaskUpdate
from app.security import require_api_key

TaskId = Annotated[int, Path(ge=1)]

router = APIRouter(
    prefix="/tasks",
    tags=["tasks"],
    dependencies=[Depends(require_api_key)],
)

_tasks: dict[int, Task] = {}
_next_id = 1


def reset_storage():
    global _next_id
    _tasks.clear()
    _next_id = 1


@router.post("", response_model=Task, status_code=201)
def create_task(payload: TaskCreate):
    global _next_id
    task = Task(id=_next_id, **payload.model_dump())
    _tasks[task.id] = task
    _next_id += 1
    return task


@router.get("", response_model=list[Task])
def list_tasks():
    return list(_tasks.values())


@router.get("/{task_id}", response_model=Task)
def get_task(task_id: TaskId):
    task = _tasks.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}", response_model=Task)
def update_task(task_id: TaskId, payload: TaskUpdate):
    task = get_task(task_id)
    changes = payload.model_dump(exclude_unset=True)
    updated = task.model_copy(update=changes)
    _tasks[task_id] = updated
    return updated


@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: TaskId):
    get_task(task_id)
    del _tasks[task_id]
