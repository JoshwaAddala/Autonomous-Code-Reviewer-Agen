from openai import OpenAI

from config import MODEL, OPENAI_API_KEY, OPENAI_MAX_RETRIES, OPENAI_TIMEOUT_SECONDS


_client: OpenAI | None = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        if not OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY is missing. Add it to your .env file.")
        _client = OpenAI(
            api_key=OPENAI_API_KEY,
            timeout=OPENAI_TIMEOUT_SECONDS,
            max_retries=OPENAI_MAX_RETRIES,
        )
    return _client


def review_code(file_path: str, code_content: str, chunk_index: int = 1, total_chunks: int = 1) -> str:
    prompt = f"""
You are a senior software architect performing a production code review.

File: {file_path}
Chunk: {chunk_index}/{total_chunks}

Return markdown with these exact sections:
- ### Summary
- ### Code Quality Issues
- ### Security Vulnerabilities
- ### Performance Improvements
- ### Best Practice Violations
- ### Suggested Refactoring
- ### Severity

Severity must include a table with columns: Issue | Severity (Low/Medium/High/Critical) | Rationale.
Only report real issues and avoid generic advice.
If no issue is found for a section, write "None identified.".
Use concise bullets and include concrete file-level examples only from the provided code.

Code:
{code_content}
"""

    response = _get_client().chat.completions.create(
        model=MODEL,
        temperature=0.2,
        messages=[
            {"role": "system", "content": "You are an expert code reviewer."},
            {"role": "user", "content": prompt},
        ],
    )

    return response.choices[0].message.content or "No review output returned."
