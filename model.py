from datetime import date, datetime
from typing import Optional
from sqlmodel import Field, SQLModel

class TodoItem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    title: str = Field(index=True)
    start_date: date = Field(index=True)
    due_date: date = Field(index=True)
    completed: bool = Field(default=False)

    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)