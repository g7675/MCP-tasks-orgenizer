"""Task data and validation rules."""
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

Status = Literal["todo", "in_progress", "done"]
Priority = Literal["low", "medium", "high"]


class Task(BaseModel):
    model_config = ConfigDict(validate_assignment=True, str_strip_whitespace=True)

    id: int
    title: str = Field(min_length=1, max_length=200)
    details: str = Field("", max_length=4000)
    due: str = ""
    priority: Priority = "medium"
    status: Status = "todo"

    @field_validator("due")
    @classmethod
    def valid_date(cls, value: str) -> str:
        if value:
            # fromisoformat alone also accepts forms like 20261217.
            if date.fromisoformat(value).isoformat() != value:
                raise ValueError("use YYYY-MM-DD")
        return value
