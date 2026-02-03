from datetime import date, datetime
from fastapi import HTTPException
from sqlmodel import Session, select
from model import TodoItem
from schemas import TodoCreate, TodoUpdate

def validate_date(start_date: date, due_date: date) -> None:
    if start_date > due_date:
        raise HTTPException(status_code=400, detail="Start date must be before due date")

def create_todo(db: Session, todo: TodoCreate) -> TodoItem:
    validate_date(todo.start_date, todo.due_date)
    
    db_todo = TodoItem(**todo.model_dump())
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo

def get_all_todos(db: Session) -> list[TodoItem]:
    return db.exec(select(TodoItem)).all()

def update_todo(db: Session, todo_id: int, todo: TodoUpdate) -> TodoItem:
    validate_date(todo.start_date, todo.due_date)

    db_todo = db.get(TodoItem, todo_id)

    if not db_todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    db_todo.title = todo.title
    db_todo.start_date = todo.start_date
    db_todo.due_date = todo.due_date
    db_todo.completed = todo.completed
    db_todo.updated_at = datetime.now()

    db.commit()
    db.refresh(db_todo)

    return db_todo

def delete_todo(db: Session, todo_id: int) -> None:
    db_todo = db.get(TodoItem, todo_id)
    if not db_todo:
        raise HTTPException(status_code=404, detail="Todo item not found")
    
    db.delete(db_todo)
    db.commit()

    return {"message": "Todo item deleted successfully"}