from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, HTTPException

from backend.config.settings import ARTIFACTS_DIR
from backend.data.models import PRReviewRequest, ReviewTask
from backend.integrations.github.service import fetch_pull_request, write_pr_artifact
from backend.input.scanner import collect_files
from backend.review.service import run_review

router = APIRouter(prefix='/api/pr', tags=['pr'])


@router.post('/review')
def review_pr(payload: PRReviewRequest) -> ReviewTask:
    try:
        pr = fetch_pull_request(payload.owner, payload.repo, payload.number, payload.token)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f'GitHub 拉取失败: {exc}') from exc

    diff_path = write_pr_artifact(Path(ARTIFACTS_DIR), pr)
    try:
        matches, skipped = collect_files(
            target_path=str(diff_path.parent),
            recursive=False,
            include_globs=[diff_path.name],
            exclude_globs=[],
            max_file_bytes=2_000_000,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    task, _, _ = run_review(
        target_matches=matches,
        skipped=skipped,
        request_dimensions=payload.dimensions,
        note=f'PR #{payload.number} {payload.note or ""}'.strip(),
    )
    return task
