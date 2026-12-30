#!/usr/bin/env python3
"""Create the labels used by the reviewer pipeline if they are missing."""

from __future__ import annotations

from reviewer_common import (
    STATIC_LABELS,
    TAXONOMY_LABEL_COLOR,
    ensure_label,
    load_index,
)


def main() -> None:
    taxonomy, _ = load_index()

    for name, metadata in STATIC_LABELS.items():
        ensure_label(name, metadata["color"], metadata["description"])
        print(f"label ready: {name}")

    for item in taxonomy:
        ensure_label(item["tag"], TAXONOMY_LABEL_COLOR, item.get("description", ""))
        print(f"label ready: {item['tag']}")


if __name__ == "__main__":
    main()
