from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TicketStatusUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    status: Literal[
        "assigned",
        "in_progress",
        "resolved",
        "closed",
    ]
    remarks: str | None = Field(default=None, max_length=500)

    @field_validator("remarks")
    @classmethod
    def empty_remarks_become_none(cls, value):
        return value or None
