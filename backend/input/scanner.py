from __future__ import annotations

from dataclasses import dataclass
from fnmatch import fnmatch
from pathlib import Path
from typing import Iterable


@dataclass
class ScanMatch:
    path: Path
    size_bytes: int
    language: str


def _detect_language(path: Path) -> str:
    mapping = {
        '.py': 'python',
        '.ts': 'typescript',
        '.tsx': 'typescriptreact',
        '.js': 'javascript',
        '.mjs': 'javascript',
        '.cjs': 'javascript',
        '.java': 'java',
        '.go': 'go',
        '.rs': 'rust',
        '.md': 'markdown',
        '.txt': 'text',
    }
    return mapping.get(path.suffix.lower(), 'unknown')


def _iter_files(root: Path, recursive: bool) -> Iterable[Path]:
    if recursive:
        yield from (p for p in root.rglob('*') if p.is_file())
    else:
        yield from (p for p in root.iterdir() if p.is_file())


def _matches_any(rel_posix: str, patterns: list[str]) -> bool:
    return any(fnmatch(rel_posix, pattern) for pattern in patterns)


def collect_files(
    target_path: str,
    recursive: bool,
    include_globs: list[str],
    exclude_globs: list[str],
    max_file_bytes: int,
) -> tuple[list[ScanMatch], int]:
    root = Path(target_path).expanduser().resolve()
    matches: list[ScanMatch] = []
    skipped = 0

    if not root.exists():
        raise FileNotFoundError(f'目标路径不存在: {root}')

    files = [root] if root.is_file() else list(_iter_files(root, recursive))
    for path in files:
        try:
            rel = path.resolve().relative_to(root if root.is_dir() else root.parent).as_posix()
        except ValueError:
            rel = path.name

        if _matches_any(rel, exclude_globs):
            skipped += 1
            continue

        if root.is_dir() and not _matches_any(rel, include_globs) and not _matches_any(path.name, include_globs):
            skipped += 1
            continue

        try:
            size = path.stat().st_size
        except OSError:
            skipped += 1
            continue

        if size > max_file_bytes:
            skipped += 1
            continue

        matches.append(ScanMatch(path=path.resolve(), size_bytes=size, language=_detect_language(path)))
    return matches, skipped
