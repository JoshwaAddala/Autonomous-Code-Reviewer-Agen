from __future__ import annotations

from datetime import datetime
from pathlib import Path

from config import MAX_REVIEW_CHARS, REPORT_DIR
from reviewer import review_code
from tools import clone_repository, get_code_files, read_file_content


def _chunk_text(text: str, chunk_size: int) -> list[str]:
    if len(text) <= chunk_size:
        return [text]

    chunks: list[str] = []
    start = 0
    overlap = max(200, chunk_size // 10)
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks


def run_code_review(repo_url: str) -> str:
    print("Cloning repository...")
    repo_path = clone_repository(repo_url)

    print("Scanning files...")
    files = get_code_files(repo_path)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    report_lines = [
        "# Code Review Report",
        "",
        f"Repo: {repo_url}",
        f"Local path: {repo_path}",
        f"Generated: {generated_at}",
        f"Files scanned: {len(files)}",
        "",
    ]

    if not files:
        report_lines.extend([
            "No supported code files found.",
            "",
        ])

    reviewed_files = 0
    skipped_files = 0

    for index, file_path in enumerate(files, start=1):
        print(f"[{index}/{len(files)}] Reviewing {file_path}...")
        content = read_file_content(file_path)
        if not content.strip():
            skipped_files += 1
            continue

        chunks = _chunk_text(content, MAX_REVIEW_CHARS)
        reviewed_files += 1
        report_lines.append(f"## File: {file_path}")
        report_lines.append("")

        for chunk_index, chunk in enumerate(chunks, start=1):
            if len(chunks) > 1:
                report_lines.append(f"### Chunk {chunk_index}/{len(chunks)}")
                report_lines.append("")

            try:
                review = review_code(
                    str(file_path),
                    chunk,
                    chunk_index=chunk_index,
                    total_chunks=len(chunks),
                )
                report_lines.append(review)
            except Exception as exc:
                report_lines.append(f"Review failed: {exc}")

            report_lines.extend(["", "---", ""])

    report_lines[5:5] = [
        f"Files reviewed: {reviewed_files}",
        f"Files skipped (empty/unreadable/too large): {skipped_files}",
        "",
    ]

    report_name = f"review_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    report_file = REPORT_DIR / report_name

    report_file.write_text("\n".join(report_lines), encoding="utf-8")

    print(f"Report saved to {report_file}")
    return str(report_file)
