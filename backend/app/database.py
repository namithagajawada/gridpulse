"""
Shared memory layer for GridPulse, backed by SQLite (zero setup, file-based).

Tables:
  accounts           - customer/account master records
  interactions        - raw + analyzed customer interactions
  knowledge_docs       - organizational knowledge base (playbooks, SOPs, docs)
  recommendations      - generated next-best-actions + their lifecycle
  outcomes            - results of executed actions, feeds the Learning Agent
  pipeline_runs        - full trace of each Planner orchestration (for the
                        "Pipeline Trace" UI panel and the architecture demo)
"""
import sqlite3
import json
import time
import uuid
from contextlib import contextmanager
from app.config import settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    id TEXT PRIMARY KEY,
    name TEXT,
    industry TEXT,
    segment TEXT,
    arr REAL,
    renewal_date TEXT,
    sites INTEGER,
    health_score REAL DEFAULT 70
);

CREATE TABLE IF NOT EXISTS interactions (
    id TEXT PRIMARY KEY,
    account_id TEXT,
    channel TEXT,
    raw_text TEXT,
    analysis_json TEXT,
    created_at REAL
);

CREATE TABLE IF NOT EXISTS knowledge_docs (
    id TEXT PRIMARY KEY,
    title TEXT,
    category TEXT,
    content TEXT
);

CREATE TABLE IF NOT EXISTS recommendations (
    id TEXT PRIMARY KEY,
    account_id TEXT,
    pipeline_run_id TEXT,
    action TEXT,
    category TEXT,
    priority INTEGER,
    confidence REAL,
    expected_outcome TEXT,
    evidence_json TEXT,
    status TEXT DEFAULT 'pending',
    created_at REAL
);

CREATE TABLE IF NOT EXISTS outcomes (
    id TEXT PRIMARY KEY,
    recommendation_id TEXT,
    result TEXT,
    notes TEXT,
    created_at REAL
);

CREATE TABLE IF NOT EXISTS pipeline_runs (
    id TEXT PRIMARY KEY,
    account_id TEXT,
    trace_json TEXT,
    created_at REAL
);
"""


def get_conn():
    conn = sqlite3.connect(settings.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def db():
    conn = get_conn()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with db() as conn:
        conn.executescript(SCHEMA)


def new_id() -> str:
    return uuid.uuid4().hex[:12]


def now() -> float:
    return time.time()


def dumps(obj) -> str:
    return json.dumps(obj, default=str)


def loads(s):
    return json.loads(s) if s else None
