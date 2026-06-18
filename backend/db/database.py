from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from typing import Iterator

from backend.config.settings import DB_PATH

_SCHEMA = """
CREATE TABLE IF NOT EXISTS scan_tasks (
    task_id TEXT PRIMARY KEY,
    status TEXT NOT NULL,
    target_path TEXT NOT NULL,
    recursive INTEGER NOT NULL,
    include_globs TEXT NOT NULL,
    exclude_globs TEXT NOT NULL,
    max_file_bytes INTEGER NOT NULL,
    total_files INTEGER NOT NULL,
    scanned_files INTEGER NOT NULL,
    skipped_files INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    note TEXT
);

CREATE TABLE IF NOT EXISTS review_tasks (
    review_id TEXT PRIMARY KEY,
    status TEXT NOT NULL,
    target_path TEXT NOT NULL,
    recursive INTEGER NOT NULL,
    dimensions TEXT NOT NULL,
    total_files INTEGER NOT NULL,
    scanned_files INTEGER NOT NULL,
    skipped_files INTEGER NOT NULL,
    issues_count INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    markdown_path TEXT,
    html_path TEXT,
    note TEXT
);

CREATE TABLE IF NOT EXISTS team_members (
    member_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    role TEXT NOT NULL,
    email TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS review_comments (
    comment_id TEXT PRIMARY KEY,
    review_id TEXT NOT NULL,
    member_id TEXT,
    content TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (review_id) REFERENCES review_tasks(review_id)
);
"""


def init_db() -> None:
    """一次性初始化数据库 schema，应在应用启动时调用。"""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute('PRAGMA journal_mode=WAL')
        conn.executescript(_SCHEMA)
        conn.commit()
    finally:
        conn.close()


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """返回一个带 Row factory 的连接上下文管理器，自动关闭。"""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()
