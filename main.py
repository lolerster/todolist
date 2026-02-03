from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session
from database import engine, init_db
from schemas import TodoCreate, TodoUpdate, TodoRead
from crud import create_todo, get_all_todos, update_todo, delete_todo
from model import TodoItem


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="Todo List", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/todos", response_model=TodoRead)
async def create_todo_item(todo: TodoCreate) -> TodoItem:
    with Session(engine) as session:
        return create_todo(session, todo)

@app.get("/todos", response_model=list[TodoRead])
async def get_all_todos_items() -> list[TodoItem]:
    with Session(engine) as session:
        return get_all_todos(session)

@app.put("/todos/{todo_id}", response_model=TodoRead)
async def update_todo_item(todo_id: int, todo: TodoUpdate) -> TodoItem:
    with Session(engine) as session:
        return update_todo(session, todo_id, todo)

@app.delete("/todos/{todo_id}", response_model=dict)
async def delete_todo_item(todo_id: int) -> dict:
    with Session(engine) as session:
        return delete_todo(session, todo_id)