from datetime import date
from sqlmodel import SQLModel

class TodoCreate(SQLModel):
    title: str
    start_date: date
    due_date: date

class TodoUpdate(SQLModel):
    title: str
    start_date: date
    due_date: date
    completed: bool

class TodoRead(SQLModel):
    id: int
    title: str
    start_date: date
    due_date: date
    completed: bool
