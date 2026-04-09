from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=500)


class SQLRequest(BaseModel):
    sql: str = Field(..., min_length=6, max_length=5000)


class SQLResponse(BaseModel):
    sql: str


class QueryResultResponse(BaseModel):
    columns: list[str]
    rows: list[dict[str, Any]]


class ExplanationResponse(BaseModel):
    explanation: str
