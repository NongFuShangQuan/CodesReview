from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from backend.app import app


def test_api_root():
    with TestClient(app) as client:
        response = client.get('/api')
        assert response.status_code == 200
        assert response.json()['message'] == '代码审查大师 API'


def test_health():
    with TestClient(app) as client:
        response = client.get('/api/health')
        assert response.status_code == 200
        assert response.json()['status'] == 'ok'


def test_create_task_and_fetch(tmp_path: Path) -> None:
    (tmp_path / 'a.py').write_text('print("hello")', encoding='utf-8')
    with TestClient(app) as client:
        created = client.post('/api/tasks', json={'target_path': str(tmp_path)}).json()
        fetched = client.get(f"/api/tasks/{created['task_id']}").json()
        assert fetched['status'] == 'completed'
        assert fetched['total_files'] >= 1
