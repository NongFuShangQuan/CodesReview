from __future__ import annotations

import logging
import uuid
from pathlib import Path

from backend.config.settings import REPORTS_DIR
from backend.data.models import (
    FileReview,
    Issue,
    ReviewReport,
    ReviewStatus,
    ReviewTask,
)
from backend.db.database import get_connection
from backend.input.scanner import ScanMatch
from backend.report.serialization import write_project_report
from backend.utils import utc_now

logger = logging.getLogger(__name__)

# 每个审查维度对应的关键字信号列表
_DIMENSION_KEYWORDS: dict[str, list[str]] = {
    'bug': ['TODO', 'HACK', 'XXX'],
    'security': ['password', 'secret', 'token', 'api_key'],
    'performance': ['sleep(', 'time.sleep', 'Thread('],
    'style': ['print(', 'pprint('],
    'maintainability': ['FIXME', 'REVIEW', 'NOSONAR'],
}


def _find_all_issues(lines: list[str], path: str, dimension: str) -> list[Issue]:
    """在代码行中查找所有与指定维度相关的关键字问题。"""
    keywords = _DIMENSION_KEYWORDS.get(dimension, [])
    issues: list[Issue] = []
    for idx, line in enumerate(lines, start=1):
        for marker in keywords:
            if marker in line:
                summary = line.split(marker, 1)[1].strip() or f'检测到 {dimension} 相关关键字: {marker}'
                issues.append(
                    Issue(
                        id=uuid.uuid4().hex[:10],
                        file_path=path,
                        line=idx,
                        severity='medium',
                        dimension=dimension,
                        summary=summary,
                        detail='基于静态关键字信号进行占位审查，后续接真实 AI 分析。',
                        suggested_fix='建议补充单元测试、完善边界条件处理或降低复杂度。',
                    )
                )
                break  # 同一行只记一次，避免重复
    return issues


def _review_single(match: ScanMatch, dimensions: list[str]) -> FileReview:
    try:
        text = match.path.read_text(encoding='utf-8', errors='ignore')
    except OSError as exc:
        logger.warning('读取文件失败 %s: %s', match.path, exc)
        text = ''

    lines = text.splitlines()
    issues: list[Issue] = []

    for dimension in dimensions:
        if dimension in _DIMENSION_KEYWORDS:
            issues.extend(_find_all_issues(lines, str(match.path), dimension))

    summary = (
        f'文件 {match.path.name} 共发现 {len(issues)} 个问题。'
        if issues
        else f'文件 {match.path.name} 未发现明显问题。'
    )
    return FileReview(
        file_path=str(match.path),
        language=match.language,
        size_bytes=match.size_bytes,
        issues=issues,
        summary=summary,
        markdown=f'## {match.path.name}\n\n{summary}\n',
    )


def _insert_review_task(task: ReviewTask) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO review_tasks (
                review_id, status, target_path, recursive, dimensions,
                total_files, scanned_files, skipped_files, issues_count,
                created_at, updated_at, markdown_path, html_path, note
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                task.review_id,
                task.status.value,
                task.target_path,
                int(task.recursive),
                ','.join(task.dimensions),
                task.total_files,
                task.scanned_files,
                task.skipped_files,
                task.issues_count,
                task.created_at.isoformat(),
                task.updated_at.isoformat(),
                task.markdown_path,
                task.html_path,
                task.note,
            ),
        )
        conn.commit()


def run_review(
    target_matches: list[ScanMatch],
    skipped: int,
    request_dimensions: list[str],
    note: str | None = None,
) -> tuple[ReviewTask, ReviewReport, list[FileReview]]:
    now = utc_now()
    reviews = [_review_single(match, request_dimensions) for match in target_matches]
    issues = [issue for review in reviews for issue in review.issues]
    review_id = f'review-{uuid.uuid4().hex[:12]}'

    temp_report = ReviewReport(
        review_id=review_id,
        status=ReviewStatus.completed,
        total_files=len(target_matches),
        issues=issues,
        markdown='',
        markdown_path='',
        html_path='',
        created_at=now,
        updated_at=now,
        note=note,
    )

    md_path, html_path = write_project_report(Path(REPORTS_DIR), temp_report, reviews)
    md_text = ''
    if Path(md_path).exists():
        try:
            md_text = Path(md_path).read_text(encoding='utf-8')
        except OSError as exc:
            logger.warning('读取生成的 Markdown 报告失败: %s', exc)
    report = temp_report.model_copy(
        update={'markdown': md_text, 'markdown_path': md_path, 'html_path': html_path}
    )

    task = ReviewTask(
        review_id=review_id,
        status=ReviewStatus.completed,
        target_path=target_matches[0].path.parent.as_posix() if target_matches else '',
        recursive=True,
        dimensions=request_dimensions,
        total_files=len(target_matches),
        scanned_files=len(target_matches),
        skipped_files=skipped,
        issues_count=len(issues),
        created_at=now,
        updated_at=now,
        markdown_path=md_path,
        html_path=html_path,
        note=note,
    )

    _insert_review_task(task)
    return task, report, reviews
