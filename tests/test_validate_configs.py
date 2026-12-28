from __future__ import annotations

import base64
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
VALIDATOR_PATH = REPO_ROOT / "scripts" / "validate_configs.py"

spec = importlib.util.spec_from_file_location("validate_configs", VALIDATOR_PATH)
assert spec is not None and spec.loader is not None
validator = importlib.util.module_from_spec(spec)
sys.modules["validate_configs"] = validator
spec.loader.exec_module(validator)


def _create_minimal_repo(root: Path) -> None:
    for d in ("claude-code", "cursor", "codex-cli", "cline", "roo-code"):
        (root / d).mkdir(parents=True, exist_ok=True)

    (root / "claude-code" / "settings.example.json").write_text(
        json.dumps(
            {
                "env": {
                    "ANTHROPIC_BASE_URL": "https://getheli.ru",
                    "ANTHROPIC_AUTH_TOKEN": "sk-heli-your-key",
                }
            }
        ),
        encoding="utf-8",
    )
    (root / "claude-code" / "setup.sh").write_text(
        '#!/usr/bin/env bash\nexport ANTHROPIC_BASE_URL="https://getheli.ru"\n',
        encoding="utf-8",
    )
    (root / "cursor" / "settings.example.json").write_text(
        json.dumps({"overrideOpenAiBaseUrl": "https://getheli.ru/v1", "openAiApiKey": "sk-heli-your-key"}),
        encoding="utf-8",
    )
    (root / "codex-cli" / "config.example.toml").write_text(
        'model_provider = "heli"\n[model_providers.heli]\nbase_url = "https://getheli.ru/v1"\nenv_key = "HELI_API_KEY"\n',
        encoding="utf-8",
    )
    (root / "cline" / "settings.example.json").write_text(
        json.dumps({"openAiBaseUrl": "https://getheli.ru/v1", "openAiApiKey": "sk-heli-your-key"}),
        encoding="utf-8",
    )
    (root / "roo-code" / "profile.example.json").write_text(
        json.dumps({"openAiBaseUrl": "https://getheli.ru/v1", "openAiApiKey": "sk-heli-your-key"}),
        encoding="utf-8",
    )


class TestValidateConfigs(unittest.TestCase):
    def test_repository_root_passes(self) -> None:
        count, errors = validator.validate_repo(REPO_ROOT)
        self.assertGreaterEqual(count, 7)
        self.assertEqual(errors, [])

    def test_claude_code_json_with_v1_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            _create_minimal_repo(root)
            (root / "claude-code" / "settings.example.json").write_text(
                json.dumps({"env": {"ANTHROPIC_BASE_URL": "https://getheli.ru/v1"}}),
                encoding="utf-8",
            )
            _, errors = validator.validate_repo(root)
            self.assertTrue(any("/v1" in e for e in errors), errors)

    def test_claude_code_script_with_v1_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            _create_minimal_repo(root)
            (root / "claude-code" / "setup.sh").write_text(
                'export ANTHROPIC_BASE_URL="https://getheli.ru/v1"\n',
                encoding="utf-8",
            )
            _, errors = validator.validate_repo(root)
            self.assertTrue(any("/v1" in e for e in errors), errors)

    def test_openai_compat_missing_v1_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            _create_minimal_repo(root)
            (root / "codex-cli" / "config.example.toml").write_text(
                '[model_providers.heli]\nbase_url = "https://getheli.ru"\n',
                encoding="utf-8",
            )
            _, errors = validator.validate_repo(root)
            self.assertTrue(any("https://getheli.ru/v1" in e for e in errors), errors)

    def test_foreign_and_http_urls_fail(self) -> None:
        for bad_url in ("https://example.com/v1", "http://getheli.ru/v1"):
            with self.subTest(bad_url=bad_url), tempfile.TemporaryDirectory() as tmpdir:
                root = Path(tmpdir)
                _create_minimal_repo(root)
                (root / "cline" / "settings.example.json").write_text(
                    json.dumps({"openAiBaseUrl": bad_url}),
                    encoding="utf-8",
                )
                _, errors = validator.validate_repo(root)
                self.assertTrue(any("disallowed URL" in e for e in errors), errors)

    def test_hardcoded_keys_fail(self) -> None:
        for leak in ("sk-heli-9a8b7c6d5e4f3a2b1c", "Bearer sk-test12345678"):
            with self.subTest(leak=leak), tempfile.TemporaryDirectory() as tmpdir:
                root = Path(tmpdir)
                _create_minimal_repo(root)
                (root / "roo-code" / "profile.example.json").write_text(
                    json.dumps({"openAiBaseUrl": "https://getheli.ru/v1", "openAiApiKey": leak}),
                    encoding="utf-8",
                )
                _, errors = validator.validate_repo(root)
                self.assertTrue(any("hardcoded" in e for e in errors), errors)

    def test_malformed_json_and_toml_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            _create_minimal_repo(root)
            (root / "cursor" / "settings.example.json").write_text("{bad json", encoding="utf-8")
            (root / "codex-cli" / "config.example.toml").write_text("[broken", encoding="utf-8")
            _, errors = validator.validate_repo(root)
            self.assertTrue(any("invalid JSON" in e for e in errors), errors)
            self.assertTrue(any("invalid TOML" in e for e in errors), errors)

    def test_blocked_term_fails(self) -> None:
        blocked = base64.b64decode("b3BlbnJvdXRlcg==").decode("utf-8")
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            _create_minimal_repo(root)
            (root / "cline" / "settings.example.json").write_text(
                json.dumps({"openAiBaseUrl": "https://getheli.ru/v1", "note": blocked}),
                encoding="utf-8",
            )
            _, errors = validator.validate_repo(root)
            self.assertTrue(any("blocked" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
