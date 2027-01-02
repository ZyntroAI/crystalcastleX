
import json

from pathlib import Path

from validate_workflows import validate_workflow


def create_policy(tmp_path, **overrides):
    settings = {
        "minimum_permissions": True,
        "require_timeout": True,
        "require_concurrency": True,
        "require_pinned_actions": True,
        "allow_pull_request_target": False,
        "allow_continue_on_error_for_security": False
    }

    settings.update(overrides)

    policy = {
        "policy": settings,
        "required_workflows": []
    }

    path = tmp_path / "policy.json"
    path.write_text(json.dumps(policy), encoding="utf-8")

    return policy


def test_valid_workflow(tmp_path):
    workflow = tmp_path / "ci.yml"

    workflow.write_text(
        """
name: CI
on:
  push:
    branches:
      - main
permissions:
  contents: read
concurrency:
  group: ci
  cancel-in-progress: true
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - name: Checkout
        uses: actions/checkout@692973e3d937129bcbf40652eb9f2f61becf334
""",
        encoding="utf-8"
    )

    errors = validate_workflow(
        workflow,
        create_policy(tmp_path)
    )

    assert errors == []


def test_missing_timeout(tmp_path):
    workflow = tmp_path / "ci.yml"

    workflow.write_text(
        """
name: CI
on:
  push:
    branches:
      - main
permissions:
  contents: read
concurrency:
  group: ci
jobs:
  test:
    runs-on: ubuntu-latest
    steps: []
""",
        encoding="utf-8"
    )

    errors = validate_workflow(
        workflow,
        create_policy(tmp_path)
    )

    assert any("timeout-minutes" in error for error in errors)


def test_unpinned_action(tmp_path):
    workflow = tmp_path / "ci.yml"

    workflow.write_text(
        """
name: CI
on:
  push:
permissions:
  contents: read
concurrency:
  group: ci
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@v4
""",
        encoding="utf-8"
    )

    errors = validate_workflow(
        workflow,
        create_policy(tmp_path)
    )

    assert any("full commit SHA" in error for error in errors)
