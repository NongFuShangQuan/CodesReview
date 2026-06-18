from __future__ import annotations

from pathlib import Path

from backend.input.scanner import collect_files


def _write(path: Path, content: str = 'x') -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')


def test_collect_files_with_include_and_exclude(tmp_path: Path) -> None:
    _write(tmp_path / 'app.py', 'print(1)')
    _write(tmp_path / 'README.md', '# readme')
    _write(tmp_path / 'pkg' / 'node' / 'a.js', 'console.log()')
    _write(tmp_path / 'pkg' / '__pycache__' / 'noise.pyc', '\x00')

    matches, skipped = collect_files(
        target_path=str(tmp_path),
        recursive=True,
        include_globs=['*.py', '*.js'],
        exclude_globs=['**/__pycache__/**', '**/node_modules/**'],
        max_file_bytes=200_000,
    )

    names = {p.path.name for p in matches}
    assert {'app.py', 'a.js'} <= names
    assert skipped >= 1
