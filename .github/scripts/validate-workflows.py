
#!/usr/bin/env python3
"""Validate GitHub Actions workflows against repository policies."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml


SHA_PATTERN = re.compile(r"^[0-9a-fA-F]{40}$")

SECURITY_WORKFLOW_KEYWORDS = {
    "security",
    "codeql",
    "secret",
    "dependency",
    "container",
    "trivy",
    "sbom",
    "attest",
}


def load_yaml(path: Path) -> dict[str, Any]:
    """Load YAML while preserving GitHub's 'on' key as a string."""
    with path.open("r", encoding="utf-8") as file:
        data = yaml.load(file, Loader=yaml.BaseLoader)

    if not isinstance(data, dict):
        raise ValueError("Workflow must contain a YAML mapping")

    return data


def load_policy(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("Policy must contain a JSON object")

    return data


def is_security_workflow(path: Path) -> bool:
    name = path.stem.lower()
    return any(keyword in name for keyword in SECURITY_WORKFLOW_KEYWORDS)


def validate_workflow(
    path: Path,
    policy: dict[str, Any],
) -> list[str]:
    """Return validation errors for a workflow."""
    errors: list[str] = []

    try:
        workflow = load_yaml(path)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        return [f"Invalid YAML: {exc}"]

    settings = policy.get("policy", {})

    if not isinstance(settings, dict):
        return ["Policy 'policy' must be a JSON object"]

    if not workflow.get("name"):
        errors.append("Missing workflow name")

    if not workflow.get("on"):
        errors.append("Missing workflow trigger 'on'")

    if settings.get("allow_pull_request_target") is False:
        if "pull_request_target" in workflow.get("on", {}):
            errors.append("pull_request_target is prohibited")

    if settings.get("require_concurrency") is True:
        if not workflow.get("concurrency"):
            errors.append("Missing workflow concurrency configuration")

    jobs = workflow.get("jobs", {})

    if not isinstance(jobs, dict) or not jobs:
        errors.append("Missing or invalid jobs configuration")
        return errors

    security_workflow = is_security_workflow(path)

    for job_name, job in jobs.items():
        if not isinstance(job, dict):
            errors.append(f"Job '{job_name}' must be a mapping")
            continue

        if settings.get("require_timeout") is True:
            if not job.get("timeout-minutes"):
                errors.append(f"Job '{job_name}' is missing timeout-minutes")

        if settings.get("minimum_permissions") is True:
            permissions = job.get(
                "permissions",
                workflow.get("permissions"),
            )
            if permissions is None:
                errors.append(
                    f"Job '{job_name}' has no explicit permissions"
                )

        if settings.get("require_concurrency") is True:
            if not workflow.get("concurrency") and not job.get("concurrency"):
                errors.append(
                    f"Job '{job_name}' is missing concurrency configuration"
                )

        steps = job.get("steps", [])

        if not isinstance(steps, list):
            errors.append(f"Job '{job_name}' steps must be a list")
            continue

        for index, step in enumerate(steps):
            if not isinstance(step, dict):
                errors.append(
                    f"Job '{job_name}' step {index + 1} must be a mapping"
                )
                continue

            action = step.get("uses", "")

            if (
                settings.get("require_pinned_actions") is True
                and action
                and not action.startswith("./")
                and not action.startswith("docker://")
            ):
                reference = action.rsplit("@", 1)

                if len(reference) != 2 or not SHA_PATTERN.fullmatch(
                    reference[1]
                ):
                    errors.append(
                        f"Job '{job_name}' step {index + 1}: "
                        f"Action must use a full commit SHA: {action}"
                    )

            if (
                security_workflow
                and settings.get(
                    "allow_continue_on_error_for_security"
                ) is False
                and step.get("continue-on-error", "").lower() == "true"
            ):
                errors.append(
                    f"Job '{job_name}' step {index + 1}: "
                    "continue-on-error is prohibited in security workflows"
                )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate GitHub Actions workflow policies"
    )

    parser.add_argument(
        "--workflows",
        default=".github/workflows",
        help="Workflow directory",
    )

    parser.add_argument(
        "--policy",
        default=".github/config/workflow-policy.json",
        help="Policy JSON file",
    )

    args = parser.parse_args()

    workflow_dir = Path(args.workflows)
    policy_path = Path(args.policy)

    if not workflow_dir.is_dir():
        print(f"ERROR: Workflow directory not found: {workflow_dir}")
        return 2

    try:
        policy = load_policy(policy_path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: Cannot load policy: {exc}")
        return 2

    required = policy.get("required_workflows", [])
    missing = [
        name
        for name in required
        if not (workflow_dir / name).is_file()
    ]

    errors: list[str] = []

    for name in missing:
        errors.append(f"Required workflow missing: {name}")

    workflows = sorted(
        list(workflow_dir.glob("*.yml"))
        + list(workflow_dir.glob("*.yaml"))
    )

    for workflow_path in workflows:
        result = validate_workflow(workflow_path, policy)

        for error in result:
            errors.append(f"{workflow_path}: {error}")

    if errors:
        print("\nWORKFLOW VALIDATION FAILED\n")

        for error in errors:
            print(f"ERROR: {error}")

        return 1

    print(
        f"SUCCESS: Validated {len(workflows)} workflow(s). "
        "All policies passed."
    )

    return 0


if __name__ == "__main__":
    sys.exit(main())
