# Autonomous Code Reviewer Agent

A production-ready, modular Python agent that:

- accepts a GitHub repository URL,
- clones the repo,
- scans code files,
- reviews code via OpenAI,
- generates a structured markdown report.

## Project Structure

- `main.py` - CLI entrypoint + optional FastAPI API
- `agent.py` - autonomous review loop
- `reviewer.py` - OpenAI review logic
- `tools.py` - clone/scan/read utilities
- `config.py` - environment configuration
- `reports/` - generated markdown reports

## Setup

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Create `.env` from `.env.example` and set your API key:

```bash
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
OPENAI_TIMEOUT_SECONDS=90
OPENAI_MAX_RETRIES=2
MAX_REVIEW_CHARS=6000
MAX_FILE_BYTES=750000
MAX_FILES_TO_REVIEW=120
```

## Production Notes

- Clones repositories with shallow history (`--depth=1`) for speed.
- Restricts review to supported source files and skips common build/dependency directories.
- Skips unreadable or oversized files using `MAX_FILE_BYTES`.
- Limits total reviewed files with `MAX_FILES_TO_REVIEW`.
- Splits large files into overlapping chunks (`MAX_REVIEW_CHARS`) for stable LLM context.
- Uses OpenAI client timeout + retries for better reliability.

## Usage

### CLI

```bash
python main.py --repo https://github.com/username/project.git
```

or interactive:

```bash
python main.py
```

### API (Optional)

```bash
uvicorn main:app --reload
```

POST request body:

```json
{
  "repo_url": "https://github.com/username/project.git"
}
```

Endpoint: `POST /review`

## Output

Reports are saved under `reports/` as timestamped markdown files.
