from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

segment = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]

class EstimateCount(BaseModel):
    model_config = ConfigDict(extra="forbid")
    check_refs: Annotated[list[segment], Field(min_length=1, max_length=12)]


class BookSlot(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
    token: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
    bench: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
    day: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
    begin_at: int
    finish_at: int
