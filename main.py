import argparse

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from agent import run_code_review

app = FastAPI(title="Autonomous Code Reviewer Agent", version="1.0.0")


class ReviewRequest(BaseModel):
    repo_url: str


@app.post("/review")
def review_repo(request: ReviewRequest):
    try:
        report_path = run_code_review(request.repo_url)
        return {"message": "Review completed", "report": report_path}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def run_cli(repo_url: str | None) -> None:
    target_repo = repo_url or input("Enter GitHub repository URL: ").strip()
    if not target_repo:
        raise ValueError("Repository URL cannot be empty.")
    run_code_review(target_repo)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Autonomous Code Reviewer Agent")
    parser.add_argument("--repo", dest="repo_url", help="GitHub repository URL")
    parser.add_argument(
        "--serve",
        action="store_true",
        help="Start FastAPI server instead of running CLI review",
    )
    parser.add_argument("--host", default="127.0.0.1", help="API host")
    parser.add_argument("--port", default=8000, type=int, help="API port")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    if args.serve:
        uvicorn.run("main:app", host=args.host, port=args.port, reload=True)
    else:
        run_cli(args.repo_url)
