from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class ScanStatus(str, Enum):
    pending = 'pending'
    running = 'running'
    completed = 'completed'
    failed = 'failed'


class ReviewStatus(str, Enum):
    pending = 'pending'
    running = 'running'
    completed = 'completed'
    failed = 'failed'


class ScanRequest(BaseModel):
    target_path: str = Field(..., min_length=1, description='待扫描文件或目录路径')
    recursive: bool = Field(True, description='是否递归扫描目录')
    include_globs: list[str] = Field(default_factory=lambda: ['*.py', '*.ts', '*.tsx', '*.js', '*.mjs', '*.cjs', '*.java', '*.go', '*.rs'])
    exclude_globs: list[str] = Field(default_factory=lambda: ['**/.git/**', '**/node_modules/**', '**/__pycache__/**', '**/.venv/**', '**/dist/**', '**/build/**'])
    max_file_bytes: int = Field(200_000, ge=1024, le=2_000_000)
    note: Optional[str] = None


class ReviewRequest(BaseModel):
    target_path: str = Field(..., min_length=1, description='待审查文件或目录路径')
    recursive: bool = True
    include_globs: list[str] = Field(default_factory=lambda: ['*.py', '*.ts', '*.tsx', '*.js'])
    exclude_globs: list[str] = Field(default_factory=lambda: ['**/.git/**', '**/node_modules/**', '**/__pycache__/**', '**/.venv/**'])
    max_file_bytes: int = Field(200_000, ge=1024, le=2_000_000)
    dimensions: list[str] = Field(default_factory=lambda: ['bug', 'security', 'performance', 'style', 'architecture', 'maintainability'])
    note: Optional[str] = None


class PRReviewRequest(BaseModel):
    owner: str = Field(..., min_length=1)
    repo: str = Field(..., min_length=1)
    number: int = Field(..., ge=1)
    token: Optional[str] = None
    dimensions: list[str] = Field(default_factory=lambda: ['bug', 'security', 'performance', 'style', 'architecture', 'maintainability'])
    note: Optional[str] = None


class TeamMemberCreate(BaseModel):
    member_id: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    role: str = Field(default='reviewer')
    email: Optional[str] = None


class TeamMember(BaseModel):
    member_id: str
    name: str
    role: str
    email: Optional[str] = None
    created_at: datetime


class ReviewCommentCreate(BaseModel):
    member_id: Optional[str] = None
    content: str = Field(..., min_length=1)


class ReviewComment(BaseModel):
    comment_id: str
    review_id: str
    member_id: Optional[str] = None
    content: str
    created_at: datetime


class ScanTask(BaseModel):
    task_id: str
    status: ScanStatus
    target_path: str
    recursive: bool
    include_globs: list[str]
    exclude_globs: list[str]
    max_file_bytes: int
    total_files: int
    scanned_files: int
    skipped_files: int
    created_at: datetime
    updated_at: datetime
    note: Optional[str] = None


class Issue(BaseModel):
    id: str
    file_path: str
    line: int
    severity: str
    dimension: str
    summary: str
    detail: str
    suggested_fix: str


class FileReview(BaseModel):
    file_path: str
    language: str
    size_bytes: int
    issues: list[Issue]
    summary: str
    markdown: str


class ReviewReport(BaseModel):
    review_id: str
    status: ReviewStatus
    total_files: int
    issues: list[Issue]
    markdown: str
    markdown_path: str
    html_path: str
    created_at: datetime
    updated_at: datetime
    note: Optional[str] = None


class ReviewTask(BaseModel):
    review_id: str
    status: ReviewStatus
    target_path: str
    recursive: bool
    dimensions: list[str]
    total_files: int
    scanned_files: int
    skipped_files: int
    issues_count: int
    created_at: datetime
    updated_at: datetime
    markdown_path: Optional[str] = None
    html_path: Optional[str] = None
    note: Optional[str] = None
