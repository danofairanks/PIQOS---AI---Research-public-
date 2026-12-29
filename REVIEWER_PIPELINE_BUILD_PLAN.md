# Build Plan: Reviewer Signup + Matching + Feedback Pipeline (Public Repo Only)

**Handoff document.** Written for whichever agent builds this — no other context assumed.
Read this file in full before writing code; the architecture decisions below are
already made, not open for re-litigation.

## Why this exists

The public site (`docs/index.html`) currently has exactly one contact mechanism:
a bare `mailto:piqosoracle@gmail.com` link. There is no way for an external
reviewer to sign up, no expertise-matching to papers, no deadline tracking, no
structured feedback intake, and no "new paper published" notification. This
was pointed out by an unsolicited LinkedIn DM pitching a GoHighLevel-based
build (CRM contact records, tag-based auto-routing, workflow automations,
follow-up emails). The diagnosis of the gap was verified and is correct. The
proposed solution is not being used: no third-party SaaS account, no OAuth
grant, no external platform holding reviewer data or email lists. Everything
below is the same functional pipeline built entirely on infrastructure this
repo already owns.

## Hard constraints (non-negotiable, do not ask to relax these)

1. **Public repo only.** Nothing here ever reads from, writes to, or references
   `PIQOS-IsoAxiomV8-` (the private repo) in any way. If a task seems to need
   that repo, stop and flag it — it doesn't.
2. **Zero recurring SaaS cost.** GitHub Actions on a public repo is free.
   GitHub Issues, Issue Forms, Discussions, and Releases are free. Nothing in
   this plan should introduce a paid subscription.
3. **Zero new third-party account.** No OAuth app, no "connect your GitHub"
   flow granted to anyone else, no new vendor signup. The one allowed
   exception is listed explicitly in Phase 3 below (reusing a mailbox this
   project already owns), and nothing else.
4. **No code authored by the outside solicitor goes anywhere near this repo.**
   This plan supersedes that pitch; it isn't an integration of it.
5. Every workflow file must be readable top-to-bottom by a human without
   needing to trust a third-party action beyond ones already common/trusted
   (prefer official `actions/*` and well-known, pinned-by-SHA actions over
   obscure ones; pin all third-party actions to a commit SHA, not a mutable
   tag).

## Architecture (decided)

Everything is GitHub-native. No external database — GitHub Issues *are* the
database.

| Subhan's pitch (GHL) | This build (GitHub-native) |
|---|---|
| Reviewer signup form | GitHub Issue Form (`.github/ISSUE_TEMPLATE/reviewer_signup.yml`) |
| Contact record with expertise tags | The signup Issue itself, labeled with expertise tags |
| Paper record + topic tags | YAML frontmatter on each paper, or a single `papers/reviewer_index.yml` |
| Webhook on publish | GitHub Actions workflow, `on: push` to `papers/published/**` |
| Auto-match to reviewers | A script in the workflow: paper tags ∩ reviewer tags |
| Deadline reminders | Scheduled (`on: schedule`) workflow scanning open review-request Issues |
| Feedback form | Second GitHub Issue Form (`.github/ISSUE_TEMPLATE/review_feedback.yml`) |
| Feedback lands on paper's record | Feedback Issue is linked/cross-referenced to the signup/assignment Issue |
| "New paper" email to followers | GitHub Releases (native "Watch → Releases only" email) + Atom feed, no code needed |

## Phases

### Phase 1 — Reviewer signup (no matching yet)
- Add `.github/ISSUE_TEMPLATE/reviewer_signup.yml`: a GitHub Issue Form with
  fields for name/handle, contact (optional email, GitHub handle preferred),
  and expertise areas as a multi-select checkbox list matching this project's
  actual topic taxonomy (pull the tag vocabulary from existing paper subject
  matter — don't invent a new taxonomy from scratch; check `papers/README.md`'s
  existing categorization first).
- Submitting the form opens a labeled Issue (e.g. `reviewer-signup` label,
  plus one label per expertise area the reviewer picked).
- Link "Sign up to review" from `docs/index.html` to this form's URL
  (`https://github.com/<owner>/<repo>/issues/new?template=reviewer_signup.yml`),
  next to or replacing the bare mailto.
- Acceptance: a test signup produces a correctly labeled Issue; the site link
  works.

### Phase 2 — Paper tagging + the match-and-notify workflow
- Decide and document a tagging convention for papers (frontmatter block at
  the top of each `.md`, or a central `papers/reviewer_index.yml` mapping
  path → tags — pick whichever is less invasive to existing published papers;
  a central index file is probably lower-friction than retrofitting
  frontmatter onto everything already published).
- Write a workflow (`on: push`, paths filter on `papers/published/**` and/or
  `papers/drafts/**` — confirm with the operator which directory should
  trigger review requests before building this) that, on a new/changed paper:
  1. Reads that paper's tags.
  2. Queries open `reviewer-signup` Issues for label overlap.
  3. For each match, opens (or updates) a `review-requested` Issue
     referencing the paper, assigns/@-mentions the matched reviewer(s) if
     they gave a GitHub handle, and applies a due-date label
     (e.g. `due:2027-01-15`) computed as signup-time + N days (N configurable,
     default suggestion: 14 days — confirm with operator).
- Acceptance: pushing a tagged test paper produces correctly assigned
  review-request Issues with a due-date label, and does nothing for
  reviewers with no tag overlap.

### Phase 3 — Reminders and feedback intake
- Scheduled workflow (daily or weekly cron) scans open `review-requested`
  Issues, comments a reminder on any past or near their due-date label, and
  optionally escalates (second label, e.g. `overdue`) past a longer threshold.
- Add `.github/ISSUE_TEMPLATE/review_feedback.yml` (structured form:
  paper reference, recommendation, comments) — submitting it opens a feedback
  Issue; the workflow or the submitter cross-links it to the original
  `review-requested` Issue, which then gets closed/labeled `reviewed`.
- **Only if the operator confirms reviewers without GitHub accounts must be
  supported by email** (not just GitHub notifications): add an email step
  using the existing `piqosoracle@gmail.com` mailbox's SMTP (a Gmail "app
  password," not a new account) via a maintained send-mail action, pinned to
  a commit SHA. This is the one place email leaves GitHub's own notification
  system — do not add it unless explicitly asked for, since it's the one
  component with marginal new surface area (a mail-relay secret in the
  repo's Actions secrets).
- Acceptance: a stale review-request gets reminded automatically; feedback
  submission closes the loop and is visibly linked to its paper.

### Phase 4 — "New paper" announcements (near-zero build)
- Confirm the publish workflow (or a manual step) creates a GitHub Release
  when a paper is promoted to `papers/published/`.
- Document for readers: "Watch this repo → Custom → Releases only" gets them
  an email per new paper, free, with no list for this project to manage or
  secure. Also surface the repo's native Releases Atom feed
  (`/releases.atom`) on the site for RSS-preferring readers.
- No code required beyond making sure a Release actually gets cut on publish.

## Explicit non-goals

- Do not build a custom CRM, dashboard, or contact database — the Issues
  list is the database.
- Do not add any OAuth integration, webhook receiver hosted off-GitHub, or
  third-party form backend unless a later, separately-approved decision
  says otherwise.
- Do not touch `PIQOS-IsoAxiomV8-`.

## Open questions for the operator (don't guess, ask)

1. Trigger directory: `papers/published/**` only, or also `papers/drafts/**`?
2. Default review turnaround (days) before a reminder, and before "overdue"?
3. Is email-for-non-GitHub-reviewers (Phase 3's optional step) wanted at all,
   or is GitHub-notification-only acceptable?
4. Expertise-tag taxonomy: reuse an existing categorization already implicit
   in `papers/README.md`, or define a new fixed list?
