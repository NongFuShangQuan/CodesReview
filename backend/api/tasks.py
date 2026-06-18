from __future__ import annotations

import json
import uuid

from fastapi import APIRouter, HTTPException

from backend.data.models import ScanRequest, ScanStatus, ScanTask
from backend.db.database import get_connection
from backend.input.scanner import collect_files
from backend.utils import utc_now

router = APIRouter(prefix='/api/tasks', tags=['tasks'])


def _insert_task(task: ScanTask) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO scan_tasks (
                task_id, status, target_path, recursive, include_globs, exclude_globs,
                max_file_bytes, total_files, scanned_files, skipped_files, created_at, updated_at, note
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                task.task_id,
                task.status.value,
                task.target_path,
                int(task.recursive),
                json.dumps(task.include_globs, ensure_ascii=False),
                json.dumps(task.exclude_globs, ensure_ascii=False),
                task.max_file_bytes,
                task.total_files,
                task.scanned_files,
                task.skipped_files,
                task.created_at.isoformat(),
                task.updated_at.isoformat(),
                task.note,
            ),
        )
        conn.commit()


def _row_to_scan_task(row) -> ScanTask:
    """将 sqlite3.Row 映射为 ScanTask。"""
    return ScanTask(
        task_id=row['task_id'],
        status=ScanStatus(row['status']),
        target_path=row['target_path'],
        recursive=bool(row['recursive']),
        include_globs=json.loads(row['include_globs']),
        exclude_globs=json.loads(row['exclude_globs']),
        max_file_bytes=row['max_file_bytes'],
        total_files=row['total_files'],
        scanned_files=row['scanned_files'],
        skipped_files=row['skipped_files'],
        created_at=row['created_at'],
        updated_at=row['updated_at'],
        note=row['note'],
    )


@router.get('/{task_id}')
def get_task(task_id: str) -> ScanTask:
    with get_connection() as conn:
        row = conn.execute('SELECT * FROM scan_tasks WHERE task_id=?', (task_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail='扫描任务不存在')
    return _row_to_scan_task(row)


@router.post('')
def create_task(payload: ScanRequest) -> ScanTask:
    now = utc_now()
    try:
        matches, skipped = collect_files(
            target_path=payload.target_path,
            recursive=payload.recursive,
            include_globs=payload.include_globs,
            exclude_globs=payload.exclude_globs,
            max_file_bytes=payload.max_file_bytes,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    task = ScanTask(
        task_id=f'scan-{uuid.uuid4().hex[:12]}',
        status=ScanStatus.completed,
        target_path=str(payload.target_path),
        recursive=payload.recursive,
        include_globs=payload.include_globs,
        exclude_globs=payload.exclude_globs,
        max_file_bytes=payload.max_file_bytes,
        total_files=len(matches),
        scanned_files=len(matches),
        skipped_files=skipped,
        created_at=now,
        updated_at=now,
        note=payload.note,
    )

    _insert_task(task)
    return task
