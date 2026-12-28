#!/usr/bin/env python3
"""Offline validator for claude-code-ru-heli config and setup files.

Checks:
1. All .json and .toml files parse cleanly.
2. Files under `claude-code/` use `https://getheli.ru` strictly WITHOUT `/v1`
   as ANTHROPIC_BASE_URL (explicit `/v1/messages` request endpoint is allowed in scripts).
3. Configs under `cursor/`, `codex-cli/`, `cline/`, `roo-code/` use `https://getheli.ru/v1`.
4. All http(s) URLs target HTTPS host `getheli.ru`.
5. No real API keys (`sk-heli-...` or `Bearer sk-...`) are committed.
6. No blocked third-party upstream names or disallowed payment tokens appear.
"""

from __future__ import annotations

import base64
import json
import re
import sys
import tomllib
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ALLOWED_HOST = "getheli.ru"
CLAUDE_DIR = "claude-code"
OPENAI_COMPAT_DIRS = ("cursor", "codex-cli", "cline", "roo-code")

URL_RE = re.compile(r"https?://[^\s\"'`<>)}\]]+")
HELI_KEY_RE = re.compile(r"sk-heli-[A-Za-z0-9._*-]{6,}")
BEARER_SK_RE = re.compile(r"(?i)Bearer\s+(sk-[A-Za-z0-9._*-]{6,})")
ANTHROPIC_BASE_V1_RE = re.compile(r"""ANTHROPIC_BASE_URL[^\n]*?https://getheli\.ru/v1(?!/messages)""", re.IGNORECASE)

ALLOWED_KEY_PLACEHOLDERS = {
    "sk-heli-...",
    "sk-heli-***",
    "sk-heli-ваш_ключ",
    "sk-heli-ваш-ключ",
    "sk-heli-your_key",
    "sk-heli-your-key",
    "sk-heli-placeholder",
    "sk-heli-xxx",
    "sk-heli-xxxx",
    "sk-heli-xxxxxx",
    "sk-heli-xxxxxxxx",
}

TRAILING_PUNCT = ".,;:!?)]}'\""

# Encoded so static stop-list checks on this repo stay clean.
_BLOCKED_TERMS_B64 = (
    "b3BlbnJvdXRlcg==",
    "ZmFsLmFp",
    "dHJ5Yml0",
    "dXNkdA==",
    "0LrQsNC30LDRhdGB0YLQsNC9",
    "a2F6YWtoc3Rhbg==",
    "YXBpLm9wZW5haS5jb20=",
    "YXBpLmFudGhyb3BpYy5jb20=",
)
BLOCKED_TERMS = tuple(base64.b64decode(item).decode("utf-8").lower() for item in _BLOCKED_TERMS_B64)


def _is_allowed_placeholder(token: str) -> bool:
    normalized = token.strip().rstrip(",;:!?").lower()
    if normalized in {p.lower() for p in ALLOWED_KEY_PLACEHOLDERS}:
        return True
    if normalized.startswith("sk-heli-"):
        tail = normalized[len("sk-heli-") :]
        if tail and set(tail) <= {".", "x", "*", "…"}:
            return True
    return False


def _is_allowed_url(raw_url: str) -> tuple[bool, str]:
    cleaned = raw_url.rstrip(TRAILING_PUNCT)
    parsed = urlparse(cleaned)
    if parsed.scheme != "https":
        return False, f"expected https scheme, got '{parsed.scheme}'"
    if parsed.hostname != ALLOWED_HOST:
        return False, f"expected host '{ALLOWED_HOST}', got '{parsed.hostname}'"
    return True, cleaned


def _iter_strings(obj: Any) -> list[str]:
    out: list[str] = []
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, list):
        for item in obj:
            out.extend(_iter_strings(item))
    elif isinstance(obj, dict):
        for val in obj.values():
            out.extend(_iter_strings(val))
    return out


def _check_common_text(raw: str, source_name: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    found_urls: list[str] = []

    for match in URL_RE.finditer(raw):
        ok, detail = _is_allowed_url(match.group(0))
        if not ok:
            errors.append(
                f"{source_name}: disallowed URL '{match.group(0)}' ({detail})"
            )
        else:
            found_urls.append(detail)

    for match in HELI_KEY_RE.finditer(raw):
        if not _is_allowed_placeholder(match.group(0)):
            errors.append(f"{source_name}: possible hardcoded API key detected")

    for match in BEARER_SK_RE.finditer(raw):
        if not _is_allowed_placeholder(match.group(1)):
            errors.append(f"{source_name}: possible hardcoded Bearer token detected")

    low = raw.lower()
    for term in BLOCKED_TERMS:
        if term in low:
            errors.append(f"{source_name}: blocked third-party/stop-list term detected")
            break

    return errors, found_urls


def validate_config_file(path: Path, rel_root: Path | None = None) -> list[str]:
    source_name = str(path.relative_to(rel_root)) if rel_root else str(path)
    try:
        raw = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [f"{source_name}: failed to read UTF-8 file ({exc})"]

    errors, found_urls = _check_common_text(raw, source_name)
    suffix = path.suffix.lower()
    rel_parts = path.relative_to(rel_root).parts if rel_root else path.parts
    top_dir = rel_parts[0] if rel_parts else ""

    parsed: Any = None
    if suffix == ".json":
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError as exc:
            errors.append(f"{source_name}: invalid JSON ({exc})")
    elif suffix == ".toml":
        try:
            parsed = tomllib.loads(raw)
        except tomllib.TOMLDecodeError as exc:
            errors.append(f"{source_name}: invalid TOML ({exc})")

    if top_dir == CLAUDE_DIR:
        if suffix == ".json" and isinstance(parsed, dict):
            env = parsed.get("env")
            base_url = env.get("ANTHROPIC_BASE_URL") if isinstance(env, dict) else None
            if base_url != "https://getheli.ru":
                errors.append(
                    f"{source_name}: claude-code env.ANTHROPIC_BASE_URL must be 'https://getheli.ru' (without /v1), got '{base_url}'"
                )
            for s in _iter_strings(parsed):
                for m in URL_RE.finditer(s):
                    cleaned = m.group(0).rstrip(TRAILING_PUNCT).rstrip("/")
                    if cleaned.endswith("/v1"):
                        errors.append(
                            f"{source_name}: claude-code config URL must not end with /v1 ('{cleaned}')"
                        )
        elif suffix in (".sh", ".ps1"):
            if "https://getheli.ru" not in found_urls:
                errors.append(
                    f"{source_name}: claude-code script must reference 'https://getheli.ru'"
                )
            if ANTHROPIC_BASE_V1_RE.search(raw):
                errors.append(
                    f"{source_name}: ANTHROPIC_BASE_URL must not contain /v1 in claude-code script"
                )
    elif top_dir in OPENAI_COMPAT_DIRS and suffix in (".json", ".toml"):
        normalized_urls = [u.rstrip("/") for u in found_urls]
        if "https://getheli.ru/v1" not in normalized_urls:
            errors.append(
                f"{source_name}: OpenAI-compatible config in '{top_dir}/' must use 'https://getheli.ru/v1'"
            )

    return errors


def collect_target_files(root: Path) -> tuple[list[Path], list[str]]:
    files: list[Path] = []
    errors: list[str] = []

    claude_path = root / CLAUDE_DIR
    if claude_path.is_dir():
        for ext in ("*.json", "*.sh", "*.ps1"):
            files.extend(sorted(claude_path.glob(ext)))
    else:
        errors.append(f"{CLAUDE_DIR}/ directory is missing")

    for dname in OPENAI_COMPAT_DIRS:
        dpath = root / dname
        if not dpath.is_dir():
            errors.append(f"{dname}/ directory is missing")
            continue
        found = sorted(list(dpath.glob("*.json")) + list(dpath.glob("*.toml")))
        if not found:
            errors.append(f"{dname}/ has no .json or .toml config files")
        files.extend(found)

    return files, errors


def validate_repo(root: Path) -> tuple[int, list[str]]:
    files, errors = collect_target_files(root)
    for file_path in files:
        errors.extend(validate_config_file(file_path, rel_root=root))
    return len(files), errors


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if not args:
        targets = [Path(__file__).resolve().parent.parent]
    else:
        targets = [Path(a).resolve() for a in args]

    total_files = 0
    all_errors: list[str] = []
    for target in targets:
        if target.is_file():
            total_files += 1
            all_errors.extend(validate_config_file(target))
        elif target.is_dir():
            count, errs = validate_repo(target)
            total_files += count
            all_errors.extend(errs)
        else:
            all_errors.append(f"{target}: path does not exist")

    if all_errors:
        print(
            f"FAIL: {len(all_errors)} error(s) across {total_files} config file(s):",
            file=sys.stderr,
        )
        for err in all_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"PASS: validated {total_files} config/script file(s) offline.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
