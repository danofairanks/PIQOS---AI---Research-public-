# Reviewer Pipeline

GitHub-native reviewer signup, matching, reminders, and feedback. It uses
only GitHub Issues, labels, Actions, and Releases. It does not use an
external database, OAuth app, or paid service, and it does not reference
the private repository.

## Operator decisions (2026-12-30)

- Trigger directories: `papers/published/**` and `papers/drafts/**`.
- Review due date: 14 days after a review request opens.
- Overdue threshold: 30 days after a review request opens.
- Email: GitHub notifications only. No SMTP relay or email secret.
- Expertise taxonomy: broad topics reused from the existing paper subject
  matter in `papers/README.md`.

The two day counts can be overridden with repository Variables named
`REVIEW_DUE_DAYS` and `REVIEW_OVERDUE_DAYS` (Settings -> Secrets and
variables -> Actions -> Variables).

## Files

| File | Purpose |
|---|---|
| `papers/reviewer_index.yml` | Central tagging convention: taxonomy plus each paper's tags. |
| `.github/ISSUE_TEMPLATE/reviewer_signup.yml` | Reviewer signup form. Opens an issue with `reviewer-signup`. |
| `.github/ISSUE_TEMPLATE/review_feedback.yml` | Structured feedback form. Opens an issue with `review-feedback`. |
| `.github/workflows/reviewer_labels.yml` | Creates missing pipeline labels on Main when pipeline files change. |
| `.github/workflows/reviewer_signup_labels.yml` | Adds one expertise label per checkbox selected in a signup issue. |
| `.github/workflows/reviewer_match.yml` | Matches changed indexed papers to open signups. Opens or updates `review-requested` issues with a `due:` label. |
| `.github/workflows/reviewer_reminders.yml` | Daily check: comments one reminder at the due date and adds `overdue` at the overdue threshold. |
| `.github/workflows/reviewer_feedback.yml` | Links a feedback issue to its open review request, adds `reviewed`, and closes the request. |
| `.github/workflows/publish_release.yml` | Creates one GitHub Release for each newly added top-level paper under `papers/published/`. |

## Tagging convention

Edit `papers/reviewer_index.yml` in the same commit that adds or moves a
paper. Use the path as the key and tags from the `taxonomy` list. A paper
with no index entry does not open a review request. A modified companion
file (for example a script or log under a paper folder) does not trigger a
request unless that exact path is in the index. If a paper moves from
`papers/drafts/` to `papers/published/` and the new path is not indexed
yet, matching uses the old draft path's tags and updates any open draft
review request instead of opening a duplicate.

Each signup issue gets one label per selected expertise area. The label
names are the long labels from the signup form; the index uses the short
tag names. The matching workflow reads both issue labels and checked
boxes, so it still works if the labeling workflow has not run yet.

## Review request lifecycle

1. Reviewer submits the signup form. The issue gets `reviewer-signup` and
   one label per selected topic.
2. A paper changes under `papers/published/**` or `papers/drafts/**` on
   Main. The workflow diffs the push, finds index entries, and matches
   tags with open signup issues.
3. For each match, it opens or updates one `review-requested` issue per
   paper and reviewer. The issue mentions the reviewer with `@handle`
   (external reviewers are not repository collaborators, so the workflow
   mentions them rather than assigning them), lists the matching tags,
   and adds a `due:YYYY-MM-DD` label.
4. The daily reminder workflow comments once when the due date is reached
   and adds `reminder-sent`. At the overdue threshold it adds `overdue`
   and comments once.
5. The reviewer opens the feedback form with the paper path. The feedback
   workflow finds the open request for that paper and reviewer, comments
   links on both issues, adds `reviewed`, and closes the request. If the
   match is missing or ambiguous, it comments on the feedback issue for a
   maintainer to resolve.

## New paper announcements

On a push to Main, `publish_release.yml` finds newly added top-level
files matching `papers/published/*.md` and creates one GitHub Release per
file, tagged `paper-<slug>`. The diff uses `--no-renames`, so a paper moved
from `papers/drafts/` to `papers/published/` still counts as newly added.
Existing releases are skipped. Readers can
watch the repository and choose Custom -> Releases only, or subscribe to
`https://github.com/danofairanks/PIQOS---AI---Research-public-/releases.atom`.
The site links to both options.

## Manual checks

- Run `python3 .github/scripts/reviewer_labels.py` with `GH_TOKEN` and
  `GITHUB_REPOSITORY` set to create missing labels.
- Check the index: every key must exist and every tag must be in the
  taxonomy. `reviewer_common.load_index()` raises on bad tags.
- To test matching without touching real papers, check the workflow log
  after pushing a small change to an indexed draft.
