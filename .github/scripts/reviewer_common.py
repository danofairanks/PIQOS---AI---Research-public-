#!/usr/bin/env python3
"""Shared helpers for the GitHub-native reviewer pipeline."""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
INDEX_PATH = ROOT / "papers" / "reviewer_index.yml"

STATIC_LABELS = {
    "reviewer-signup": {
        "color": "1d76db",
        "description": "Reviewer signup issue from the issue form",
    },
    "review-requested": {
        "color": "d93f0b",
        "description": "Open review request for a paper",
    },
    "review-feedback": {
        "color": "5319e7",
        "description": "Structured review feedback issue",
    },
    "reviewed": {
        "color": "0e8a16",
        "description": "Review feedback was linked to this request",
    },
    "reminder-sent": {
        "color": "fbca04",
        "description": "A due-date reminder was posted on this request",
    },
    "overdue": {
        "color": "b60205",
        "description": "This review request passed the overdue threshold",
    },
}
TAXONOMY_LABEL_COLOR = "c5def5"


def repo() -> str:
    value = os.environ.get("GITHUB_REPOSITORY", "").strip()
    if not value:
        raise RuntimeError("GITHUB_REPOSITORY is not set")
    return value


def load_index(path: Path = INDEX_PATH) -> tuple[list[dict[str, str]], dict[str, list[str]]]:
    import yaml

    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    taxonomy = data.get("taxonomy") or []
    papers = data.get("papers") or {}
    tags = [item["tag"] for item in taxonomy]
    if len(tags) != len(set(tags)):
        raise ValueError("duplicate taxonomy tags")
    for entry in taxonomy:
        if not entry.get("tag") or not entry.get("label"):
            raise ValueError("each taxonomy item needs a tag and a label")
    for paper_path, paper_tags in papers.items():
        if not isinstance(paper_tags, list) or not paper_tags:
            raise ValueError(f"{paper_path} needs a non-empty tag list")
        unknown = [tag for tag in paper_tags if tag not in tags]
        if unknown:
            raise ValueError(f"{paper_path} has unknown tags: {unknown}")
    return taxonomy, papers


def taxonomy_names(taxonomy: list[dict[str, str]]) -> tuple[dict[str, dict[str, str]], dict[str, str]]:
    by_tag = {item["tag"]: item for item in taxonomy}
    label_to_tag = {item["label"]: item["tag"] for item in taxonomy}
    return by_tag, label_to_tag


def api(method: str, path: str, payload: Any | None = None, *, allow_404: bool = False) -> Any:
    base = os.environ.get("GITHUB_API_URL", "https://api.github.com").rstrip("/")
    url = path if path.startswith("http") else base + path
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GH_TOKEN or GITHUB_TOKEN is not set")
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "piqos-reviewer-pipeline",
    }
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8")
            return json.loads(body) if body.strip() else None
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")
        if allow_404 and exc.code == 404:
            return None
        raise RuntimeError(f"GitHub API {method} {path} failed ({exc.code}): {detail}") from exc


def paginate(path: str, params: dict[str, Any] | None = None) -> list[Any]:
    items: list[Any] = []
    query = dict(params or {})
    query["per_page"] = 100
    page = 1
    while True:
        page_query = dict(query)
        page_query["page"] = page
        separator = "&" if "?" in path else "?"
        batch = api("GET", f"{path}{separator}{urllib.parse.urlencode(page_query)}")
        if not batch:
            break
        items.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return items


def issue_path(number: int | str) -> str:
    return f"/repos/{repo()}/issues/{number}"


def get_issue(number: int | str) -> dict[str, Any]:
    return api("GET", issue_path(number))


def ensure_label(name: str, color: str = "ededed", description: str = "") -> dict[str, Any]:
    encoded = urllib.parse.quote(name, safe="")
    existing = api("GET", f"/repos/{repo()}/labels/{encoded}", allow_404=True)
    if existing:
        return existing
    try:
        return api(
            "POST",
            f"/repos/{repo()}/labels",
            {"name": name, "color": color, "description": description[:100]},
        )
    except RuntimeError as exc:
        if "422" in str(exc):
            existing = api("GET", f"/repos/{repo()}/labels/{encoded}", allow_404=True)
            if existing:
                return existing
        raise


def add_labels(number: int | str, labels: list[str]) -> None:
    labels = sorted({label for label in labels if label})
    if not labels:
        return
    api("POST", f"{issue_path(number)}/labels", {"labels": labels})


def remove_label(number: int | str, name: str) -> None:
    encoded = urllib.parse.quote(name, safe="")
    api("DELETE", f"{issue_path(number)}/labels/{encoded}", allow_404=True)


def parse_sections(body: str | None) -> dict[str, str]:
    sections: dict[str, str] = {}
    current: str | None = None
    buffer: list[str] = []
    for line in (body or "").splitlines():
        heading = re.match(r"^###\s+(.+?)\s*$", line)
        if heading:
            if current is not None:
                sections[current] = "\n".join(buffer).strip()
            current = heading.group(1).strip()
            buffer = []
        elif current is not None:
            buffer.append(line)
    if current is not None:
        sections[current] = "\n".join(buffer).strip()
    return sections


def section_value(body: str | None, heading: str) -> str:
    wanted = heading.casefold()
    for name, value in parse_sections(body).items():
        if name.casefold() == wanted or name.casefold().startswith(wanted):
            return value.strip()
    return ""


def selected_checkboxes(text: str | None) -> set[str]:
    labels = set()
    for line in (text or "").splitlines():
        match = re.match(r"^\s*-\s*\[[xX]\]\s+(.+?)\s*$", line)
        if match:
            labels.add(match.group(1).strip())
    return labels


def parse_github_handle(text: str | None) -> str | None:
    cleaned = (text or "").strip()
    if not cleaned:
        return None
    match = re.search(r"@([A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?)", cleaned)
    if match:
        return match.group(1)
    first_line = cleaned.splitlines()[0].strip().strip("`")
    match = re.fullmatch(
        r"([A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?)", first_line
    )
    return match.group(1) if match else None


def paper_marker(paper: str, signup_number: int | str) -> str:
    return f'<!-- reviewer-pipeline paper="{paper}" signup="{signup_number}" -->'


def markdown_link(text: str, url: str) -> str:
    return f"[{text}]({url})"


def paper_title(path: str) -> str:
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    match = re.search(r"^#\s+(.+)$", text, re.M)
    if not match:
        return Path(path).stem
    return re.sub(r"\s+", " ", match.group(1).strip())
