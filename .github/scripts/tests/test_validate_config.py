
import json

from validate_config import (
    validate_dependabot,
    validate_json_schema,
)


def test_valid_json_schema(tmp_path):
    config = tmp_path / "workflow-policy.json"
    schema = tmp_path / "workflow-policy.schema.json"

    config.write_text(
        json.dumps({
            "version": "1.0.0",
            "policy": {
                "minimum_permissions": True,
                "require_timeout": True,
                "require_concurrency": True,
                "require_pinned_actions": True,
                "allow_pull_request_target": False,
                "allow_continue_on_error_for_security": False
            },
            "required_workflows": ["ci.yml"]
        }),
        encoding="utf-8"
    )

    schema.write_text(
        json.dumps({
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "type": "object",
            "required": ["version", "policy", "required_workflows"],
            "properties": {
                "version": {"type": "string"},
                "policy": {"type": "object"},
                "required_workflows": {"type": "array"}
            }
        }),
        encoding="utf-8"
    )

    assert validate_json_schema(config, schema) == []


def test_invalid_json_schema(tmp_path):
    config = tmp_path / "config.json"
    schema = tmp_path / "schema.json"

    config.write_text(
        '{"version": 123}',
        encoding="utf-8"
    )

    schema.write_text(
        json.dumps({
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "type": "object",
            "required": ["version"],
            "properties": {
                "version": {"type": "string"}
            }
        }),
        encoding="utf-8"
    )

    errors = validate_json_schema(config, schema)

    assert errors
    assert any("version" in error for error in errors)


def test_valid_dependabot(tmp_path):
    path = tmp_path / "dependabot.yml"

    path.write_text(
        """
version: 2
updates:
  - package-ecosystem: npm
    directory: /frontend
    schedule:
      interval: weekly
""",
        encoding="utf-8"
    )

    assert validate_dependabot(path) == []


def test_invalid_dependabot_directory(tmp_path):
    path = tmp_path / "dependabot.yml"

    path.write_text(
        """
version: 2
updates:
  - package-ecosystem: npm
    directory: frontend
    schedule:
      interval: weekly
""",
        encoding="utf-8"
    )

    errors = validate_dependabot(path)

    assert any("directory" in error for error in errors)
