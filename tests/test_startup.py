from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from backend.config import settings
from backend.db import database


def test_startup_creates_output_dirs(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(settings, 'PROJECT_ROOT', tmp_path)
    monkeypatch.setattr(settings, 'DATA_DIR', tmp_path / 'data')
    monkeypatch.setattr(settings, 'DB_PATH', tmp_path / 'data' / 'app.db')
    monkeypatch.setattr(settings, 'REPORTS_DIR', tmp_path / 'output' / 'reports')
    monkeypatch.setattr(settings, 'ARTIFACTS_DIR', tmp_path / 'output' / 'artifacts')
    monkeypatch.setattr(settings, 'LOG_DIR', tmp_path / 'logs')
    monkeypatch.setattr(database, 'DB_PATH', tmp_path / 'data' / 'app.db')

    from backend.app import app, ensure_directories
    monkeypatch.setattr('backend.logging_config.setup_logging', lambda: None)

    ensure_directories()

    with TestClient(app) as client:
        assert client.get('/api/health').status_code == 200

    assert (tmp_path / 'logs').exists()
    assert (tmp_path / 'output' / 'reports').exists()
    assert (tmp_path / 'data').exists()
