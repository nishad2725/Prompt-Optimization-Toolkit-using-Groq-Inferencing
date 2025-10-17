# db/models.py
"""
SQLModel definitions and DB helpers for runs/results.
Lightweight persistence using SQLite (file: prompt_opt.db).
"""
from typing import Optional, List
from sqlmodel import Field, SQLModel, create_engine, Session, select
import uuid
import os
import json
from datetime import datetime

DB_PATH = os.getenv("PROMPT_DB_PATH", "prompt_opt.db")
ENGINE = create_engine(f"sqlite:///{DB_PATH}", echo=False, connect_args={"check_same_thread": False})

class Result(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    run_id: str = Field(index=True)
    variant_id: str
    prompt: str
    output: str
    latency_ms: Optional[int] = 0
    similarity: Optional[float] = 0.0
    weighted_score: Optional[float] = 0.0
    raw: Optional[str] = None  # store JSON string

class Run(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    run_id: str = Field(default_factory=lambda: str(uuid.uuid4()), index=True)
    task: str = Field(index=True)
    model: str
    sample_id: str
    status: str = Field(default="queued")  # queued, running, done, failed
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

def create_db_and_tables():
    SQLModel.metadata.create_all(ENGINE)

def save_run_metadata(task: str, model: str, sample_id: str, run_id: Optional[str]=None) -> str:
    run_id = run_id or str(uuid.uuid4())
    r = Run(run_id=run_id, task=task, model=model, sample_id=sample_id, status="queued")
    with Session(ENGINE) as s:
        s.add(r)
        s.commit()
    return run_id

def update_run_status(run_id: str, status: str):
    with Session(ENGINE) as s:
        q = s.exec(select(Run).where(Run.run_id == run_id)).first()
        if q:
            q.status = status
            q.updated_at = datetime.utcnow()
            s.add(q)
            s.commit()

def save_result(run_id: str, variant_id: str, prompt: str, output: str, latency_ms: int, similarity: float, weighted_score: float, raw: dict):
    with Session(ENGINE) as s:
        item = Result(run_id=run_id,
                      variant_id=variant_id,
                      prompt=prompt,
                      output=output,
                      latency_ms=latency_ms,
                      similarity=similarity,
                      weighted_score=weighted_score,
                      raw=json.dumps(raw))
        s.add(item)
        s.commit()

def get_run_status(run_id: str) -> dict:
    with Session(ENGINE) as s:
        run = s.exec(select(Run).where(Run.run_id == run_id)).first()
        if not run:
            return {"error": "run not found"}
        results = s.exec(select(Result).where(Result.run_id == run_id)).all()
        return {"run_id": run.run_id, "status": run.status, "results": [r.__dict__ for r in results]}
