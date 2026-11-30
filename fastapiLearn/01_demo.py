from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import json
from pathlib import Path

FILE = Path("tasks.txt")




app = FastAPI(title="Learning FatApi")

# pydantic models
class TaskCreate(BaseModel):
    title:str
    done:bool=False

class TaskUpdate(BaseModel):
    title:str | None = None
    done : bool | None = None

class Task(TaskCreate):
    id:int

tasks : dict[int, Task] = {}
next_id = 1


def load_tasks() -> dict[int, Task]:
    """Read tasks from the task.txt and return as dict"""
    if not FILE.exists()  or FILE.read_text(encoding="utf-8").strip() == "" :
        return {}
    raw_list = json.loads(FILE.read_text(encoding="utf-8"))
    return {item["id"]:Task(**item) for item in raw_list}


def save_tasks(tasks: dict[int, Task]) -> None:
    """Write all tasks to tasks.txt as formatted JSON text."""
    data = [task.model_dump() for task in tasks.values()]
    FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")

# CREATE -> Save new task to tasks.txt
@app.post("/tasks", status_code=201)
def create_task(data: TaskCreate) -> Task:
    tasks = load_tasks()
    next_id = max(tasks.keys(), default=0) + 1

    task = Task(id=next_id, **data.model_dump())
    tasks[next_id] = task
    save_tasks(tasks)
    return task


# READ ALL -> Fetch from tasks.txt
@app.get("/tasks")
def get_tasks() -> list[Task]:
    tasks = load_tasks()
    return list(tasks.values())


# READ ONE -> Fetch one from tasks.txt
@app.get("/tasks/{task_id}")
def get_task(task_id: int) -> Task:
    tasks = load_tasks()
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks[task_id]


# UPDATE -> Modify and save back to tasks.txt
@app.patch("/tasks/{task_id}")
def update_task(task_id: int, data: TaskUpdate) -> Task:
    tasks = load_tasks()
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    changes = data.model_dump(exclude_unset=True)
    tasks[task_id] = tasks[task_id].model_copy(update=changes)
    save_tasks(tasks)
    return tasks[task_id]


# DELETE -> Remove and save back to tasks.txt
@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    tasks = load_tasks()
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    del tasks[task_id]
    save_tasks(tasks)

"""
@app.get("/")
def home():
    # here returning the json
    return {"message": "Hello, FastAPI!"}

# create a task
@app.post("/tasks", status_code=201)
def create_task(data : TaskCreate) -> Task:
    global next_id 
    task = Task(id=next_id, **data.model_dump())
    tasks[next_id] = task
    next_id += 1
    return task


@app.get("/tasks")
def get_tasks() -> list[Task] :
    return list(tasks.values())

@app.get("/tasks/{task_id}")
def get_task(task_id : int) -> Task:
    if task_id not in tasks:
        raise HTTPException(status_code=404,detail="Task not found")
    return tasks[task_id]

@app.patch("/tasks/{task_id}")
def update_task(task_id : int, data:TaskUpdate) -> Task :
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task Not found")
    changes = data.model_dump(exclude_unset=True)
    tasks[task_id]=task[task_id].model_copy(update=changes)
    return tasks[task_id]

# DELETE -> Remove a task
@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    del tasks[task_id]

"""
