from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "check-docs.py"


def create_docs_fixture(tmp_path: Path) -> Path:
    docs_dir = tmp_path / "docs"
    (docs_dir / "guides").mkdir(parents=True)
    (docs_dir / "drafts").mkdir(parents=True)
    (docs_dir / "_partials").mkdir(parents=True)
    (docs_dir / "archive").mkdir(parents=True)

    (docs_dir / "index.md").write_text(
        "# Home\n\nSee [Setup](guides/setup.md) and [External](https://example.com).\n",
        encoding="utf-8",
    )
    (docs_dir / "guides" / "setup.md").write_text(
        "# Setup\n\nBack to [Home](../index.md) or [Section](#top).\n",
        encoding="utf-8",
    )
    (docs_dir / "_draft_note.md").write_text("# Draft\n", encoding="utf-8")
    (docs_dir / "drafts" / "wip.md").write_text("# WIP\n", encoding="utf-8")
    (docs_dir / "_partials" / "banner.md").write_text("# Banner\n", encoding="utf-8")
    (docs_dir / "archive" / "old.md").write_text("# Old\n", encoding="utf-8")

    config_path = tmp_path / "mkdocs.yml"
    config_path.write_text(
        "\n".join(
            [
                "site_name: Test KB",
                "nav:",
                "  - Home: index.md",
                "  - Setup: guides/setup.md",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return config_path


def run_check_docs(
    config_path: Path,
    *extra_args: str,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT_PATH), "--config", str(config_path), *extra_args],
        capture_output=True,
        text=True,
        check=False,
    )


def test_passes_with_excluded_drafts_and_extra_exclude_dir(tmp_path: Path) -> None:
    config_path = create_docs_fixture(tmp_path)
    summary_file = tmp_path / "summary.md"

    proc = run_check_docs(
        config_path,
        "--exclude-dir",
        "archive",
        "--summary-file",
        str(summary_file),
    )

    assert proc.returncode == 0
    assert "Docs check passed: 2 active file(s) in nav, 0 broken relative links." in proc.stdout

    summary = summary_file.read_text(encoding="utf-8")
    assert "| Total Markdown files discovered | 6 |" in summary
    assert "| Excluded (drafts / `_` prefixes) | 4 |" in summary
    assert "| Active Markdown files checked | 2 |" in summary
    assert "| Unreferenced (orphans) | 0 (PASS) |" in summary
    assert "| Broken relative links | 0 (PASS) |" in summary


def test_detects_orphan_markdown_file(tmp_path: Path) -> None:
    config_path = create_docs_fixture(tmp_path)
    orphan = tmp_path / "docs" / "guides" / "unlisted.md"
    orphan.write_text("# Unlisted\n", encoding="utf-8")

    proc = run_check_docs(config_path)

    assert proc.returncode == 1
    assert "::error::Found Markdown files under docs/ not listed in mkdocs.yml nav:" in proc.stdout
    assert "docs/guides/unlisted.md" in proc.stdout


def test_detects_broken_relative_link_and_ignores_code_blocks(tmp_path: Path) -> None:
    config_path = create_docs_fixture(tmp_path)
    index_md = tmp_path / "docs" / "index.md"
    index_md.write_text(
        "\n".join(
            [
                "# Home",
                "",
                "Valid: [Setup](guides/setup.md)",
                "Broken: [Missing](guides/does-not-exist.md)",
                "Inline code ignored: `[Fake](guides/missing-inline.md)`",
                "",
                "```markdown",
                "[Fake in fence](guides/missing-fence.md)",
                "```",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    proc = run_check_docs(config_path)

    assert proc.returncode == 1
    assert "Broken relative link target 'guides/does-not-exist.md'" in proc.stdout
    assert "missing-inline.md" not in proc.stdout
    assert "missing-fence.md" not in proc.stdout
