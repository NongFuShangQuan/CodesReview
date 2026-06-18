from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import httpx

logger = logging.getLogger(__name__)

_GITHUB_API = 'https://api.github.com'
_REQUEST_TIMEOUT = 30.0
_MAX_RETRIES = 2


@dataclass
class PullRequestPayload:
    owner: str
    repo: str
    number: int
    title: str
    head_ref: str
    base_ref: str
    diff_text: str


def _headers(token: Optional[str]) -> dict[str, str]:
    headers = {'Accept': 'application/vnd.github+json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    return headers


def _get_with_retry(client: httpx.Client, url: str, **kwargs) -> httpx.Response:
    """带简单重试的 GET 请求。"""
    last_exc: Exception | None = None
    for attempt in range(1, _MAX_RETRIES + 1):
        try:
            resp = client.get(url, **kwargs)
            resp.raise_for_status()
            return resp
        except httpx.HTTPError as exc:
            logger.warning('GitHub 请求失败 (第 %d/%d 次): %s', attempt, _MAX_RETRIES, exc)
            last_exc = exc
    raise last_exc  # type: ignore[misc]


def fetch_pull_request(owner: str, repo: str, number: int, token: Optional[str] = None) -> PullRequestPayload:
    pr_url = f'{_GITHUB_API}/repos/{owner}/{repo}/pulls/{number}'

    with httpx.Client(timeout=_REQUEST_TIMEOUT, headers=_headers(token), follow_redirects=True) as client:
        pr_resp = _get_with_retry(client, pr_url)
        pr = pr_resp.json()

        # 单独请求 diff 格式
        diff_resp = _get_with_retry(
            client,
            pr_url,
            headers={**_headers(token), 'Accept': 'application/vnd.github.v3.diff'},
        )

    return PullRequestPayload(
        owner=owner,
        repo=repo,
        number=number,
        title=pr.get('title', ''),
        head_ref=pr.get('head', {}).get('ref', ''),
        base_ref=pr.get('base', {}).get('ref', ''),
        diff_text=diff_resp.text,
    )


def write_pr_artifact(target_dir: Path, payload: PullRequestPayload) -> Path:
    target_dir.mkdir(parents=True, exist_ok=True)
    diff_path = target_dir / f'{payload.owner}-{payload.repo}-pr-{payload.number}.diff'
    diff_path.write_text(payload.diff_text, encoding='utf-8')
    return diff_path
