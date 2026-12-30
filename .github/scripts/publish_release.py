#!/usr/bin/env python3
"""Create one GitHub Release for each newly added published paper."""

from __future__ import annotations

import os
import re
import subprocess
import urllib.parse
from pathlib import Path

from reviewer_common import api, paper_title, repo


def added_paper_paths(before: str, after: str) -> list[str]:
    if not before or set(before) == {"0"}:
        print("No previous commit SHA in this push event; skipping releases.")
        return []
    result = subprocess.run(
        [
            "git",
            "diff",
            # A paper moved from drafts/ to published/ is a rename to Git.
            # --no-renames makes it show as an added file in published/.
            "--no-renames",
            "--diff-filter=A",
            "--name-only",
            before,
            after,
            "--",
            "papers/published",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    paths = []
    for line in result.stdout.splitlines():
        path = line.strip()
        if re.fullmatch(r"papers/published/[^/]+\.md", path) and Path(path).exists():
            paths.append(path)
    return sorted(set(paths))


def release_tag(path: str) -> str:
    stem = Path(path).stem.lower()
    slug = re.sub(r"[^a-z0-9.-]+", "-", stem).strip("-.")
    return f"paper-{slug}"


def main() -> None:
    before = os.environ.get("BEFORE_SHA", "")
    after = os.environ.get("AFTER_SHA", "")
    if not after:
        raise RuntimeError("AFTER_SHA is not set")

    paths = added_paper_paths(before, after)
    if not paths:
        print("No newly added top-level paper under papers/published.")
        return

    for path in paths:
        title = paper_title(path)
        tag = release_tag(path)
        encoded_tag = urllib.parse.quote(tag, safe="")
        existing = api(
            "GET",
            f"/repos/{repo()}/releases/tags/{encoded_tag}",
            allow_404=True,
        )
        if existing:
            print(f"Release already exists for {path} (tag {tag}); skipping.")
            continue

        paper_url = f"https://github.com/{repo()}/blob/{after}/{path}"
        body = f"""New paper published: **{title}**

Read the paper: {paper_url}

Paper index: https://github.com/{repo()}/blob/Main/papers/README.md

<!-- reviewer-pipeline release path="{path}" -->
"""
        release = api(
            "POST",
            f"/repos/{repo()}/releases",
            {
                "tag_name": tag,
                "target_commitish": after,
                "name": title,
                "body": body,
                "draft": False,
                "prerelease": False,
            },
        )
        print(f"Created release {tag}: {release.get('html_url', '')}")


if __name__ == "__main__":
    main()
