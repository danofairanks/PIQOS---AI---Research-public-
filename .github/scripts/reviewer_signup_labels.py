#!/usr/bin/env python3
"""Apply expertise labels to a reviewer signup issue from its checkboxes."""

from __future__ import annotations

import os

from reviewer_common import (
    STATIC_LABELS,
    TAXONOMY_LABEL_COLOR,
    add_labels,
    ensure_label,
    get_issue,
    load_index,
    remove_label,
    section_value,
    selected_checkboxes,
    taxonomy_names,
)


def main() -> None:
    issue_number = int(os.environ["ISSUE_NUMBER"])
    issue = get_issue(issue_number)
    labels = {label["name"] for label in issue.get("labels", [])}
    if "reviewer-signup" not in labels:
        print(f"Issue #{issue_number} is not a reviewer signup; nothing to do.")
        return

    taxonomy, _ = load_index()
    by_tag, label_to_tag = taxonomy_names(taxonomy)
    body = issue.get("body") or ""
    selected_labels = selected_checkboxes(section_value(body, "Expertise areas"))
    selected_tags = {label_to_tag[label] for label in selected_labels if label in label_to_tag}
    unknown = sorted(label for label in selected_labels if label not in label_to_tag)

    if unknown:
        print(f"Warning: unrecognized checkbox labels on #{issue_number}: {unknown}")

    current_tags = {name for name in labels if name in by_tag}
    to_add = sorted(selected_tags - current_tags)
    to_remove = sorted(current_tags - selected_tags)

    for tag in to_add:
        ensure_label(tag, TAXONOMY_LABEL_COLOR, by_tag[tag].get("description", ""))
    if to_add:
        add_labels(issue_number, to_add)
    for tag in to_remove:
        remove_label(issue_number, tag)

    ensure_label(
        "reviewer-signup",
        STATIC_LABELS["reviewer-signup"]["color"],
        STATIC_LABELS["reviewer-signup"]["description"],
    )
    print(
        f"Issue #{issue_number}: added expertise labels {to_add}, removed {to_remove}."
    )


if __name__ == "__main__":
    main()
