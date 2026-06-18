from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from backend.app import app


def test_create_review_and_fetch_report(tmp_path: Path) -> None:
    (tmp_path / 'sample.py').write_text('password = "123"\nprint("x")\n', encoding='utf-8')
    (tmp_path / 'clean.py').write_text('x=1\n', encoding='utf-8')

    with TestClient(app) as client:
        task = client.post('/api/reviews', json={
            'target_path': str(tmp_path),
            'recursive': True,
            'include_globs': ['*.py'],
            'exclude_globs': ['**/__pycache__/**'],
            'dimensions': ['security', 'style'],
        }).json()

        assert task['status'] == 'completed'
        assert task['issues_count'] >= 2

        report = client.get(f"/api/reviews/{task['review_id']}/report").json()
        assert report['status'] == 'completed'
        assert report['markdown'].startswith('# 代码审查报告')
        assert Path(report['markdown_path']).exists()
        assert Path(report['html_path']).exists()
