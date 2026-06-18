from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from backend.app import app


def test_history_and_comments_flow(tmp_path: Path) -> None:
    (tmp_path / 'app.py').write_text('password = "x"\n', encoding='utf-8')
    with TestClient(app) as client:
        review = client.post('/api/reviews', json={'target_path': str(tmp_path), 'dimensions': ['security']}).json()
        reviews = client.get('/api/reviews').json()
        assert any(r['review_id'] == review['review_id'] for r in reviews)

        member = client.post('/api/team/members', json={'member_id': 'alice', 'name': 'Alice', 'role': 'reviewer'}).json()
        members = client.get('/api/team/members').json()
        assert any(m['member_id'] == 'alice' for m in members)

        comment = client.post(f"/api/reviews/{review['review_id']}/comments", json={'member_id': 'alice', 'content': '需要修复凭据硬编码问题'}).json()
        comments = client.get(f"/api/reviews/{review['review_id']}/comments").json()
        assert len(comments) >= 1
        assert comments[0]['content'] == '需要修复凭据硬编码问题'
