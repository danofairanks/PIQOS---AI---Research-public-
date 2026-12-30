#!/usr/bin/env python3
"""Comment due-date reminders and add overdue labels to review requests."""

from __future__ import annotations

import os
import re
from datetime import date, datetime, timedelta, timezone
from typing import Any

from reviewer_common import (
    STATIC_LABELS,
    add_labels,
    api,
    ensure_label,
    issue_path,
    paginate,
    repo,
)

DUE_DAYS = int(os.environ.get("REVIEW_DUE_DAYS", "14") or "14")
OVERDUE_DAYS = int(os.environ.get("REVIEW_OVERDUE_DAYS", "30") or "30")


def issue_created_date(issue: dict[str, Any]) -> date:
    stamp = issue.get("created_at") or ""
    return datetime.fromisoformat(stamp.replace("Z", "+00:00")).date()


def find_mention(body: str | None) -> str | None:
    match = re.search(r"@([A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?)", body or "")
    return f"@{match.group(1)}" if match else None


def main() -> None:
    today = datetime.now(timezone.utc).date()
    issues = [
        issue
        for issue in paginate(
            f"/repos/{repo()}/issues", {"state": "open", "labels": "review-requested"}
        )
        if "pull_request" not in issue
    ]
    print(f"Checking {len(issues)} open review request(s) on {today.isoformat()}.")

    for issue in issues:
        labels = {label["name"] for label in issue.get("labels", [])}
        created = issue_created_date(issue)
        due_label = next(
            (name for name in labels if name.startswith("due:")), None
        )
        due_date = None
        if due_label:
            try:
                due_date = date.fromisoformat(due_label.split(":", 1)[1])
            except ValueError:
                due_date = None
        if due_date is None:
            due_date = created + timedelta(days=DUE_DAYS)

        remind = today >= due_date and "reminder-sent" not in labels
        overdue = (today - created).days >= OVERDUE_DAYS and "overdue" not in labels
        if not remind and not overdue:
            continue

        messages = []
        if remind:
            messages.append(f"Reminder: this review request is due on {due_date.isoformat()}.")
        if overdue:
            messages.append(
                f"This review request is now overdue (threshold: {OVERDUE_DAYS} days)."
            )
        mention = find_mention(issue.get("body"))
        prefix = f"{mention} " if mention else ""
        comment = (
            prefix
            + " ".join(messages)
            + "\n\nWhen you send feedback, use the review feedback form."
        )
        api(
            "POST",
            f"{issue_path(issue['number'])}/comments",
            {"body": comment},
        )

        if remind:
            ensure_label(
                "reminder-sent",
                STATIC_LABELS["reminder-sent"]["color"],
                STATIC_LABELS["reminder-sent"]["description"],
            )
            add_labels(issue["number"], ["reminder-sent"])
        if overdue:
            ensure_label(
                "overdue",
                STATIC_LABELS["overdue"]["color"],
                STATIC_LABELS["overdue"]["description"],
            )
            add_labels(issue["number"], ["overdue"])
        print(f"Updated request #{issue['number']}: remind={remind}, overdue={overdue}")


if __name__ == "__main__":
    main()
