from __future__ import annotations

import logging
import uuid
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, HTTPException

from backend.data.models import ReviewComment, ReviewCommentCreate, ReviewReport, ReviewRequest, ReviewStatus, ReviewTask
from backend.db.database import get_connection
from backend.input.scanner import collect_files
from backend.report.serialization import write_project_report
from backend.review.service import run_review
from backend.utils import utc_now

logger = logging.getLogger(__name__)

router = APIRouter(prefix='/api/reviews', tags=['reviews'])


def _task_from_row(row) -> ReviewTask:
    """将 sqlite3.Row 映射为 ReviewTask。"""
    return ReviewTask(
        review_id=row['review_id'],
        status=ReviewStatus(row['status']),
        target_path=row['target_path'],
        recursive=bool(row['recursive']),
        dimensions=[d for d in (row['dimensions'] or '').split(',') if d],
        total_files=row['total_files'],
        scanned_files=row['scanned_files'],
        skipped_files=row['skipped_files'],
        issues_count=row['issues_count'],
        created_at=row['created_at'],
        updated_at=row['updated_at'],
        markdown_path=row['markdown_path'],
        html_path=row['html_path'],
        note=row['note'],
    )


@router.get('')
def list_reviews() -> list[ReviewTask]:
    with get_connection() as conn:
        rows = conn.execute('SELECT * FROM review_tasks ORDER BY created_at DESC').fetchall()
    return [_task_from_row(r) for r in rows]


@router.post('')
def create_review(payload: ReviewRequest) -> ReviewTask:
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

    task, _, _ = run_review(
        target_matches=matches,
        skipped=skipped,
        request_dimensions=payload.dimensions,
        note=payload.note,
    )
    return task


@router.get('/{review_id}/report')
def get_review_report(review_id: str) -> ReviewReport:
    with get_connection() as conn:
        row = conn.execute('SELECT * FROM review_tasks WHERE review_id=?', (review_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail='审查任务不存在')

    md_path = row['markdown_path']
    html_path = row['html_path']
    md_text = ''
    try:
        if md_path and Path(md_path).exists():
            md_text = Path(md_path).read_text(encoding='utf-8')
    except OSError as exc:
        logger.warning('读取报告 Markdown 文件失败: %s', exc)

    return ReviewReport(
        review_id=row['review_id'],
        status=ReviewStatus(row['status']),
        total_files=row['total_files'],
        issues=[],
        markdown=md_text,
        markdown_path=md_path or '',
        html_path=html_path or '',
        created_at=row['created_at'],
        updated_at=row['updated_at'],
        note=row['note'],
    )


@router.post('/{review_id}/comments')
def add_comment(review_id: str, payload: ReviewCommentCreate) -> ReviewComment:
    with get_connection() as conn:
        exists = conn.execute('SELECT 1 FROM review_tasks WHERE review_id=?', (review_id,)).fetchone()
        if not exists:
            raise HTTPException(status_code=404, detail='审查任务不存在')
        now = utc_now()
        comment = ReviewComment(
            comment_id=f'cmt-{uuid.uuid4().hex[:10]}',
            review_id=review_id,
            member_id=payload.member_id,
            content=payload.content,
            created_at=now,
        )
        conn.execute(
            'INSERT INTO review_comments VALUES (?, ?, ?, ?, ?)',
            (comment.comment_id, comment.review_id, comment.member_id, comment.content, comment.created_at.isoformat()),
        )
        conn.commit()
    return comment


@router.get('/{review_id}/comments')
def list_comments(review_id: str) -> list[ReviewComment]:
    with get_connection() as conn:
        rows = conn.execute(
            'SELECT * FROM review_comments WHERE review_id=? ORDER BY created_at',
            (review_id,),
        ).fetchall()
    return [
        ReviewComment(
            comment_id=r['comment_id'],
            review_id=r['review_id'],
            member_id=r['member_id'],
            content=r['content'],
            created_at=r['created_at'],
        )
        for r in rows
    ]
