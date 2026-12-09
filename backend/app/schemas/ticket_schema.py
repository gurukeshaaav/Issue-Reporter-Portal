from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TicketCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    reporter_name: str = Field(..., min_length=2, max_length=100)
    reporter_email: str | None = None

    block_id: int = Field(..., gt=0)
    floor_id: int = Field(..., gt=0)
    venue_id: int = Field(..., gt=0)
    authority_id: int = Field(..., gt=0)

    issue_title: str = Field(..., min_length=5, max_length=150)
    issue_description: str = Field(..., min_length=10, max_length=2000)

    priority: Literal["low", "medium", "high"] = "medium"


class TicketTrack(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    ticket_number: str = Field(..., min_length=1)
    reporter_token: str = Field(..., min_length=20)
