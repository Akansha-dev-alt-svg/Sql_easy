from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .database import initialize_database
from .explain_query import explain_sql
from .models import ExplanationResponse, QueryResultResponse, QuestionRequest, SQLRequest, SQLResponse
from .query_generator import SQLGenerationError, generate_sql
from .sql_executor import SQLExecutionError, execute_select_query, validate_select_query


app = FastAPI(title="AI SQL Query Generator & Data Explorer", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event() -> None:
    initialize_database()


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/generate-sql", response_model=SQLResponse)
def create_sql(request: QuestionRequest) -> SQLResponse:
    try:
        sql = generate_sql(request.question)
        return SQLResponse(sql=sql)
    except SQLGenerationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/run-query", response_model=QueryResultResponse)
def run_query(request: SQLRequest) -> QueryResultResponse:
    try:
        columns, rows = execute_select_query(request.sql)
        return QueryResultResponse(columns=columns, rows=rows)
    except SQLExecutionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/explain-sql", response_model=ExplanationResponse)
def describe_sql(request: SQLRequest) -> ExplanationResponse:
    try:
        validate_select_query(request.sql)
    except SQLExecutionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return ExplanationResponse(explanation=explain_sql(request.sql))
