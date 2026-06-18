from __future__ import annotations

from pathlib import Path

from backend.data.models import FileReview, Issue, ReviewReport


def _severity_rank(value: str) -> int:
    return {'high': 0, 'medium': 1, 'low': 2}.get(value, 3)


def _render_issue_row(idx: int, issue: Issue) -> str:
    return (
        f'| {idx} | `{issue.file_path}` | {issue.line} | {issue.severity} | {issue.dimension} '
        f'| {issue.summary} | {issue.suggested_fix} |'
    )


def build_project_markdown(reviews: list[FileReview], report: ReviewReport) -> str:
    lines: list[str] = []
    lines.append('# 代码审查报告')
    lines.append('')
    lines.append(f'- 审查 ID：`{report.review_id}`')
    lines.append(f'- 扫描文件数：`{report.total_files}`')
    lines.append(f'- 问题总数：`{len(report.issues)}`')
    lines.append('')

    top_issues = sorted(report.issues, key=lambda x: _severity_rank(x.severity))[:20]
    if top_issues:
        lines.append('## 关键问题 Top 20')
        lines.append('')
        lines.append('| # | 文件 | 行号 | 严重等级 | 维度 | 摘要 | 建议修复 |')
        lines.append('|---|---|---:|---|---|---|---|')
        for idx, issue in enumerate(top_issues, start=1):
            lines.append(_render_issue_row(idx, issue))
        lines.append('')

    lines.append('## 文件审查明细')
    lines.append('')
    for review in reviews:
        lines.append(f'### `{review.file_path}`')
        lines.append('')
        lines.append(f'- 语言：{review.language}')
        lines.append(f'- 大小：{review.size_bytes} bytes')
        lines.append(f'- 问题数：{len(review.issues)}')
        lines.append('')
        if review.summary:
            lines.append('> ' + review.summary.replace('\n', ' '))
            lines.append('')
        if review.issues:
            lines.append('| # | 行号 | 严重等级 | 维度 | 摘要 |')
            lines.append('|---|---:|---|---|---|')
            for idx, issue in enumerate(review.issues, start=1):
                lines.append(f'| {idx} | {issue.line} | {issue.severity} | {issue.dimension} | {issue.summary} |')
            lines.append('')
        lines.append('---')
        lines.append('')

    return '\n'.join(lines)


def build_html(markdown_text: str, report: ReviewReport) -> str:
    escaped = markdown_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    summary_html = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <title>代码审查报告 {report.review_id}</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; margin: 24px; color: #1f2937; }}
    h1, h2, h3 {{ color: #111827; }}
    .metric {{ display: inline-block; padding: 10px 14px; margin: 6px 8px 6px 0; border: 1px solid #e5e7eb; border-radius: 8px; background: #f9fafb; }}
    pre {{ background: #111827; color: #f9fafb; padding: 16px; border-radius: 8px; overflow: auto; }}
    .header {{ margin-bottom: 24px; }}
  </style>
</head>
<body>
  <div class="header">
    <h1>代码审查报告</h1>
    <div><span class="metric">Review ID: {report.review_id}</span><span class="metric">Files: {report.total_files}</span><span class="metric">Issues: {len(report.issues)}</span></div>
  </div>
  <pre>{escaped}</pre>
</body>
</html>
"""
    return summary_html


def write_project_report(output_dir: Path, report: ReviewReport, reviews: list[FileReview]) -> tuple[str, str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    md = build_project_markdown(reviews, report)
    html = build_html(md, report)
    md_path = output_dir / f'{report.review_id}.md'
    html_path = output_dir / f'{report.review_id}.html'
    md_path.write_text(md, encoding='utf-8')
    html_path.write_text(html, encoding='utf-8')
    return str(md_path), str(html_path)
