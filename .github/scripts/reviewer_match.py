#!/usr/bin/env python3
"""Match changed papers to open reviewer signups and open review requests."""

from __future__ import annotations

import os
import re
import subprocess
import urllib.parse
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from reviewer_common import (
    STATIC_LABELS,
    add_labels,
    api,
    ensure_label,
    issue_path,
    load_index,
    paginate,
    paper_marker,
    paper_title,
    parse_github_handle,
    parse_sections,
    repo,
    section_value,
    selected_checkboxes,
    taxonomy_names,
)

DUE_DAYS = int(os.environ.get("REVIEW_DUE_DAYS", "14") or "14")


def changed_paths(before: str, after: str) -> list[tuple[str, str | None]]:
    if not before or set(before) == {"0"}:
        print("No previous commit SHA in this push event; skipping matching.")
        return []
    result = subprocess.run(
        [
            "git",
            "diff",
            "--name-status",
            "-M",
            before,
            after,
            "--",
            "papers/published",
            "papers/drafts",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    paths: list[tuple[str, str | None]] = []
    for line in result.stdout.splitlines():
        parts = line.split("\t")
        if not parts:
            continue
        status = parts[0]
        if status.startswith("D"):
            continue
        if status.startswith("R") and len(parts) >= 3:
            paths.append((parts[2], parts[1]))
        elif status.startswith("C") and len(parts) >= 3:
            paths.append((parts[2], None))
        elif len(parts) >= 2:
            paths.append((parts[1], None))
    unique: dict[str, str | None] = {}
    for path, old_path in paths:
        unique.setdefault(path, old_path)
    return sorted(unique.items())


def issue_created_date(issue: dict[str, Any]) -> date:
    stamp = issue.get("created_at") or ""
    return datetime.fromisoformat(stamp.replace("Z", "+00:00")).date()


def reviewer_from_issue(
    issue: dict[str, Any],
    by_tag: dict[str, dict[str, str]],
    label_to_tag: dict[str, str],
) -> dict[str, Any] | None:
    labels = {label["name"] for label in issue.get("labels", [])}
    tags = {name for name in labels if name in by_tag}
    body = issue.get("body") or ""
    for label in selected_checkboxes(section_value(body, "Expertise areas")):
        if label in label_to_tag:
            tags.add(label_to_tag[label])
    if not tags:
        return None

    handle = parse_github_handle(section_value(body, "GitHub handle"))
    author = (issue.get("user") or {}).get("login") or ""
    if not handle:
        handle = author
    if not handle:
        return None
    return {
        "number": issue["number"],
        "url": issue.get("html_url", ""),
        "username": author,
        "handle": handle,
        "tags": tags,
    }


def feedback_form_url(paper: str) -> str:
    title = urllib.parse.quote(f"Review feedback: {paper}")
    return (
        f"https://github.com/{repo()}/issues/new"
        f"?template=review_feedback.yml&title={title}"
    )


def request_body(
    paper: str,
    title: str,
    signup: dict[str, Any],
    matched_tags: list[str],
    due_date: str,
    after: str,
) -> str:
    blob_url = f"https://github.com/{repo()}/blob/{after}/{paper}"
    form_url = feedback_form_url(paper)
    tag_text = ", ".join(f"`{tag}`" for tag in matched_tags)
    return f"""{paper_marker(paper, signup['number'])}
## Review request

**Paper:** [{paper}]({blob_url})
**Title:** {title}
**Reviewer:** @{signup['handle']} (signup #{signup['number']})
**Matched tags:** {tag_text}
**Due date:** {due_date}

Please review this paper. To send feedback, open the [review feedback form]({form_url}) and use `{paper}` as the paper reference.
"""


def find_open_request(
    paper: str, signup_number: int | str, open_requests: list[dict[str, Any]]
) -> dict[str, Any] | None:
    marker = paper_marker(paper, signup_number)
    for issue in open_requests:
        if marker in (issue.get("body") or ""):
            return issue
    return None


def ensure_request(
    paper: str,
    title: str,
    signup: dict[str, Any],
    matched_tags: list[str],
    due_date: str,
    after: str,
    open_requests: list[dict[str, Any]],
    aliases: list[str] | None = None,
) -> None:
    existing = find_open_request(paper, signup["number"], open_requests)
    if not existing:
        for alias in aliases or []:
            existing = find_open_request(alias, signup["number"], open_requests)
            if existing:
                break
    body = request_body(paper, title, signup, matched_tags, due_date, after)
    issue_title = f"Review requested: {paper}"

    if existing:
        existing_labels = {label["name"] for label in existing.get("labels", [])}
        due_label = next(
            (name for name in existing_labels if name.startswith("due:")), None
        )
        if due_label:
            due_date = due_label.split(":", 1)[1]
        body = request_body(paper, title, signup, matched_tags, due_date, after)
        api(
            "PATCH",
            issue_path(existing["number"]),
            {"title": issue_title, "body": body},
        )
        existing["body"] = body
        if not due_label:
            due_label = f"due:{due_date}"
            ensure_label(due_label, "fef2c0", f"Review due date {due_date}")
            add_labels(existing["number"], [due_label])
        print(f"Updated review request #{existing['number']} for {paper} and {signup['handle']}")
        return

    due_label = f"due:{due_date}"
    ensure_label(
        "review-requested",
        STATIC_LABELS["review-requested"]["color"],
        STATIC_LABELS["review-requested"]["description"],
    )
    ensure_label(due_label, "fef2c0", f"Review due date {due_date}")
    created = api(
        "POST",
        f"/repos/{repo()}/issues",
        {
            "title": issue_title,
            "body": body,
            "labels": ["review-requested", due_label],
        },
    )
    open_requests.append(created)
    print(
        f"Opened review request #{created['number']} for {paper} and {signup['handle']} (due {due_date})"
    )


def main() -> None:
    before = os.environ.get("BEFORE_SHA", "")
    after = os.environ.get("AFTER_SHA", "")
    if not after:
        raise RuntimeError("AFTER_SHA is not set")

    paths = changed_paths(before, after)
    if not paths:
        print("No changed paper files under papers/published or papers/drafts.")
        return

    taxonomy, papers = load_index()
    by_tag, label_to_tag = taxonomy_names(taxonomy)

    changed_papers: list[tuple[str, str, str | None]] = []
    skipped: list[str] = []
    for path, old_path in paths:
        if not Path(path).exists():
            continue
        if path in papers:
            changed_papers.append((path, path, old_path))
        elif old_path and old_path in papers:
            # A paper moved from drafts/ to published/ can keep the tags
            # from its old path if the new path is not indexed yet.
            changed_papers.append((path, old_path, old_path))
        else:
            skipped.append(path)
    if skipped:
        print(f"Skipped {len(skipped)} changed file(s) with no reviewer index entry: {skipped}")
    if not changed_papers:
        print("No changed paper has a reviewer index entry; nothing to match.")
        return

    signup_issues = [
        issue
        for issue in paginate(
            f"/repos/{repo()}/issues", {"state": "open", "labels": "reviewer-signup"}
        )
        if "pull_request" not in issue
    ]
    reviewers = [
        reviewer
        for issue in signup_issues
        if (reviewer := reviewer_from_issue(issue, by_tag, label_to_tag)) is not None
    ]
    print(f"Found {len(reviewers)} open reviewer signup(s) with expertise tags.")

    open_requests = [
        issue
        for issue in paginate(
            f"/repos/{repo()}/issues", {"state": "open", "labels": "review-requested"}
        )
        if "pull_request" not in issue
    ]

    for paper, index_path, old_path in changed_papers:
        paper_tags = set(papers[index_path])
        title = paper_title(paper)
        matches = [
            reviewer
            for reviewer in reviewers
            if paper_tags & reviewer["tags"]
        ]
        if not matches:
            print(f"No reviewer match for {paper} (tags: {sorted(paper_tags)}).")
            continue
        aliases = [old_path] if old_path and old_path != paper else []
        for reviewer in matches:
            matched_tags = sorted(paper_tags & reviewer["tags"])
            existing = find_open_request(paper, reviewer["number"], open_requests)
            if not existing:
                for alias in aliases:
                    existing = find_open_request(alias, reviewer["number"], open_requests)
                    if existing:
                        break
            if existing:
                due_date = (
                    next(
                        (
                            label["name"].split(":", 1)[1]
                            for label in existing.get("labels", [])
                            if label["name"].startswith("due:")
                        ),
                        None,
                    )
                    or (
                        datetime.now(timezone.utc).date() + timedelta(days=DUE_DAYS)
                    ).isoformat()
                )
            else:
                due_date = (
                    datetime.now(timezone.utc).date() + timedelta(days=DUE_DAYS)
                ).isoformat()
            ensure_request(
                paper,
                title,
                reviewer,
                matched_tags,
                due_date,
                after,
                open_requests,
                aliases=aliases,
            )


if __name__ == "__main__":
    main()
