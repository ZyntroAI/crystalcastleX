
#!/usr/bin/env python3
"""Validate repository configuration and JSON Schema policies."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_CONFIG_DIR = ROOT / ".github" / "config"
DEFAULT_SCHEMA_DIR = ROOT / ".github" / "schemas"
DEFAULT_DEPENDABOT = ROOT / ".github" / "dependabot.yml"


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("JSON root must be an object")

    return data


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    if not isinstance(data, dict):
        raise ValueError("YAML root must be a mapping")

    return data


def validate_json_schema(
    config_path: Path,
    schema_path: Path,
) -> list[str]:
    errors: list[str] = []

    try:
        config = load_json(config_path)
        schema = load_json(schema_path)

        Draft202012Validator.check_schema(schema)

        validator = Draft202012Validator(schema)

        for error in sorted(
            validator.iter_errors(config),
            key=lambda item: list(map(str, item.absolute_path)),
        ):
            location = ".".join(
                str(part) for part in error.absolute_path
            ) or "<root>"

            errors.append(f"{location}: {error.message}")

    except (
        OSError,
        ValueError,
        json.JSONDecodeError,
    ) as exc:
        errors.append(str(exc))

    return errors


def validate_dependabot(path: Path) -> list[str]:
    errors: list[str] = []

    try:
        config = load_yaml(path)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        return [f"Invalid Dependabot YAML: {exc}"]

    if config.get("version") != 2:
        errors.append("Dependabot version must be 2")

    updates = config.get("updates")

    if not isinstance(updates, list) or not updates:
        errors.append("Dependabot updates must be a non-empty list")
        return errors

    seen: set[tuple[str, str]] = set()

    for index, update in enumerate(updates):
        prefix = f"updates[{index}]"

        if not isinstance(update, dict):
            errors.append(f"{prefix} must be an object")
            continue

        ecosystem = update.get("package-ecosystem")
        directory = update.get("directory")
        schedule = update.get("schedule")

        if not ecosystem:
            errors.append(f"{prefix}: missing package-ecosystem")

        if not isinstance(directory, str) or not directory.startswith("/"):
            errors.append(f"{prefix}: directory must start with '/'")

        if isinstance(ecosystem, str) and isinstance(directory, str):
            key = (ecosystem, directory)

            if key in seen:
                errors.append(
                    f"{prefix}: duplicate ecosystem and directory: {key}"
                )

            seen.add(key)

        if not isinstance(schedule, dict):
            errors.append(f"{prefix}: schedule must be an object")
            continue

        if schedule.get("interval") not in {
            "daily",
            "weekly",
            "monthly",
            "yearly",
            "cron",
        }:
            errors.append(f"{prefix}: invalid schedule interval")

    return errors


def validate_configs(
    config_dir: Path,
    schema_dir: Path,
    dependabot_path: Path,
) -> list[str]:
    errors: list[str] = []

    for config_path in sorted(config_dir.glob("*.json")):
        schema_path = schema_dir / (
            f"{config_path.stem}.schema.json"
        )

        if not schema_path.is_file():
            errors.append(
                f"{config_path}: missing schema {schema_path}"
            )
            continue

        for error in validate_json_schema(
            config_path,
            schema_path,
        ):
            errors.append(f"{config_path}: {error}")

    if dependabot_path.exists():
        for error in validate_dependabot(dependabot_path):
            errors.append(
                f"{dependabot_path}: {error}"
            )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate repository configuration files"
    )

    parser.add_argument(
        "--config-dir",
        type=Path,
        default=DEFAULT_CONFIG_DIR,
    )

    parser.add_argument(
        "--schema-dir",
        type=Path,
        default=DEFAULT_SCHEMA_DIR,
    )

    parser.add_argument(
        "--dependabot",
        type=Path,
        default=DEFAULT_DEPENDABOT,
    )

    args = parser.parse_args()

    if not args.config_dir.is_dir():
        print(f"ERROR: Config directory not found: {args.config_dir}")
        return 2

    if not args.schema_dir.is_dir():
        print(f"ERROR: Schema directory not found: {args.schema_dir}")
        return 2

    errors = validate_configs(
        args.config_dir,
        args.schema_dir,
        args.dependabot,
    )

    if errors:
        print("\nCONFIGURATION VALIDATION FAILED\n")

        for error in errors:
            print(f"ERROR: {error}")

        return 1

    print("SUCCESS: Configuration validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
