from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from backend.app import app


def test_pr_review_endpoint_uses_stubbed_github(monkeypatch) -> None:
    from backend.api import pr as pr_api

    class FakePR:
        owner = 'octocat'
        repo = 'hello-world'
        number = 1
        title = 'Add feature'
        head_ref = 'feature'
        base_ref = 'main'
        diff_text = 'password = "123"\nprint("ok")\n'

    def fake_fetch(owner: str, repo: str, number: int, token=None):
        return FakePR()

    def fake_write(target_dir: Path, payload):
        target_dir.mkdir(parents=True, exist_ok=True)
        path = target_dir / 'fake.diff'
        path.write_text(payload.diff_text, encoding='utf-8')
        return path

    monkeypatch.setattr(pr_api, 'fetch_pull_request', fake_fetch)
    monkeypatch.setattr(pr_api, 'write_pr_artifact', fake_write)

    with TestClient(app) as client:
        task = client.post('/api/pr/review', json={
            'owner': 'octocat',
            'repo': 'hello-world',
            'number': 1,
            'dimensions': ['security'],
        }).json()

        assert task['status'] == 'completed'
        assert task['total_files'] >= 1
