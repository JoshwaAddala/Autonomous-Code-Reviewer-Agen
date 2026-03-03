import os
import shutil
from pathlib import Path
from typing import Iterable
from urllib.parse import urlparse

import git

from config import CLONE_DIR, MAX_FILE_BYTES, MAX_FILES_TO_REVIEW, REVIEW_EXTENSIONS

EXCLUDED_DIRS = {
    ".git",
    "node_modules",
    "dist",
    "build",
    "venv",
    ".venv",
    "__pycache__",
    ".next",
}


def _is_valid_repo_url(repo_url: str) -> bool:
    if repo_url.startswith("git@github.com:") and repo_url.endswith(".git"):
        return True

    parsed = urlparse(repo_url)
    if parsed.scheme not in {"http", "https"}:
        return False
    if parsed.netloc not in {"github.com", "www.github.com"}:
        return False
    return parsed.path.endswith(".git")


def clone_repository(repo_url: str) -> Path:
    if not _is_valid_repo_url(repo_url):
        raise ValueError("Invalid repository URL. Provide a valid GitHub URL.")

    CLONE_DIR.mkdir(parents=True, exist_ok=True)

    repo_name = repo_url.rstrip("/").split("/")[-1].replace(".git", "")
    repo_path = CLONE_DIR / repo_name

    if repo_path.exists():
        shutil.rmtree(repo_path)

    git.Repo.clone_from(repo_url, repo_path, multi_options=["--depth=1"])
    return repo_path


def get_code_files(
    repo_path: Path,
    extensions: Iterable[str] = REVIEW_EXTENSIONS,
    max_files: int = MAX_FILES_TO_REVIEW,
) -> list[Path]:
    code_files: list[Path] = []
    normalized_extensions = tuple(ext.lower() for ext in extensions)

    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [directory for directory in dirs if directory not in EXCLUDED_DIRS]
        for file_name in files:
            if file_name.lower().endswith(normalized_extensions):
                code_files.append(Path(root) / file_name)
                if len(code_files) >= max_files:
                    return sorted(code_files)

    return sorted(code_files)


def read_file_content(file_path: Path) -> str:
    try:
        if file_path.stat().st_size > MAX_FILE_BYTES:
            return ""
        with file_path.open("r", encoding="utf-8", errors="ignore") as source:
            return source.read()
    except OSError:
        return ""
