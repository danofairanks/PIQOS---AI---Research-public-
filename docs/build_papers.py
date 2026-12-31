#!/usr/bin/env python3
"""Build standalone, readable HTML pages for every papers/published/*.md file.

Why this exists: the docs/ site used to send every paper click straight to
github.com's own blob viewer -- not reader-friendly, and on mobile it tends
to hand off to the GitHub app instead of staying on the site. This script
renders each paper to self-contained preprint-style HTML under docs/papers/,
rewriting every in-body link so it still resolves correctly from that new
location: links to another paper in this same converted set become local
.html links, and every other link (case studies, protocols, drafts, a
paper's own supplementary subfolder, external URLs) becomes an absolute
github.com link so nothing breaks.

Usage: python3 docs/build_papers.py
Run again whenever papers/published/*.md changes; it is idempotent and
regenerates every output file from scratch (no incremental state).
Pair with make_paper_pdfs.mjs to (re)generate the per-paper PDF downloads
after this script has run.
"""
import html
import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLISHED_DIR = os.path.join(REPO_ROOT, "papers", "published")
OUT_DIR = os.path.join(REPO_ROOT, "docs", "papers")
GITHUB_REPO = "danofairanks/PIQOS---AI---Research-public-"
GITHUB_BRANCH = "Main"

LINK_RE = re.compile(r'\]\(\s*([^)\s]+)(\s+"[^"]*")?\s*\)')
H1_RE = re.compile(r'^#\s+(.+?)\s*$', re.MULTILINE)
STRIP_MD_RE = re.compile(r'[*_`]')


def slug_for(path):
    return os.path.splitext(os.path.basename(path))[0]


def github_url(repo_relative_path, is_dir):
    kind = "tree" if is_dir else "blob"
    return f"https://github.com/{GITHUB_REPO}/{kind}/{GITHUB_BRANCH}/{repo_relative_path}"


def rewrite_link(target, published_slugs):
    """Resolve one markdown link target found inside a papers/published/*.md
    file and return its replacement. target excludes the optional
    'title' suffix and any surrounding quotes -- callers pass the raw
    captured URL/path only."""
    if re.match(r'^[a-zA-Z][a-zA-Z0-9+.\-]*:', target):
        return target  # absolute URL (http, https, mailto, ...) -- leave as is
    if target.startswith("#"):
        return target  # in-page anchor -- leave as is (toc extension IDs it)

    path_part, _, fragment = target.partition("#")
    if not path_part:
        return target

    resolved = os.path.normpath(os.path.join("papers", "published", path_part))
    resolved = resolved.replace(os.sep, "/")

    if resolved.startswith("papers/published/") and resolved.endswith(".md"):
        candidate_slug = slug_for(resolved)
        if candidate_slug in published_slugs:
            new_target = f"{candidate_slug}.html"
            return f"{new_target}#{fragment}" if fragment else new_target

    abs_path = os.path.join(REPO_ROOT, resolved)
    if os.path.isdir(abs_path):
        url = github_url(resolved, is_dir=True)
    elif os.path.isfile(abs_path):
        url = github_url(resolved, is_dir=False)
    else:
        print(f"  WARNING: link target not found on disk, left unchanged: {target}", file=sys.stderr)
        return target
    return f"{url}#{fragment}" if fragment else url


def rewrite_all_links(markdown_text, published_slugs):
    def _sub(m):
        target, title = m.group(1), m.group(2) or ""
        new_target = rewrite_link(target, published_slugs)
        return f"]({new_target}{title})"
    return LINK_RE.sub(_sub, markdown_text)


def extract_title(markdown_text, fallback):
    m = H1_RE.search(markdown_text)
    if not m:
        return fallback
    return STRIP_MD_RE.sub("", m.group(1)).strip()


def extract_description(markdown_text):
    for line in markdown_text.splitlines():
        line = line.strip()
        if not line or line.startswith(("#", ">", "|", "-", "*", "**", "---")):
            continue
        text = STRIP_MD_RE.sub("", line)
        text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
        if len(text) > 20:
            return (text[:220] + "...") if len(text) > 220 else text
    return "A PIQOS AI Research (Public) paper."


def render_toc_tokens(tokens):
    if not tokens:
        return ""
    items = []
    for t in tokens:
        label = t["name"]  # already HTML-rendered/escaped by the toc extension
        sub = render_toc_tokens(t.get("children") or [])
        items.append(f'<li><a href="#{t["id"]}">{label}</a>{sub}</li>')
    return "<ul>" + "".join(items) + "</ul>"


def build_toc_html(toc_tokens):
    # toc_tokens is a one-element tree rooted at the document's own H1
    # (every paper has exactly one). Render only its children so the TOC
    # doesn't open by restating the page's own title as its first entry.
    children = toc_tokens[0].get("children") if toc_tokens else None
    if not children:
        return "<p>(no sections)</p>"
    return f'<nav class="toc">{render_toc_tokens(children)}</nav>'


PAGE_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} -- PIQOS AI Research (Public)</title>
<meta name="description" content="{description}">
<link rel="stylesheet" href="../assets/style.css">
<link rel="stylesheet" href="../assets/paper.css">
<!--
  Generated by docs/build_papers.py from papers/published/{slug}.md.
  Do not hand-edit -- edit the source paper and re-run the build script.
-->
</head>
<body>

<header class="site-header">
  <div class="header-inner">
    <a class="site-title" href="../index.html#top">PIQOS AI Research (Public)</a>
    <nav class="site-nav">
      <a href="../index.html#papers">Papers</a>
      <a href="../index.html#protocols">Protocols</a>
      <a href="../index.html#tools">Tools</a>
      <a href="../index.html#case-studies">Case Studies</a>
      <a href="../scan.html">Scan a Paper</a>
      <a href="https://github.com/{repo}">Repository</a>
    </nav>
  </div>
</header>

<main id="top">
  <div class="paper-toolbar">
    <a class="back-link" href="../index.html#papers">&larr; All papers</a>
    <span class="tag">{status}</span>
    <a class="btn" href="{slug}.pdf" download>Download PDF</a>
    <a class="btn-secondary" href="{github_blob_url}">View source on GitHub</a>
  </div>

  <div class="paper-toc">
    <details open>
      <summary>On this page</summary>
      {toc_html}
    </details>
  </div>

  <article class="paper-body">
{body_html}
  </article>

  <p class="paper-footer-note">
    Rendered from <a href="{github_blob_url}">{slug}.md</a> in
    <a href="https://github.com/{repo}">PIQOS AI Research (Public)</a>,
    released under the MIT License. AI tools are used as drafting and
    research aids; see the repository's own
    <a href="https://github.com/{repo}#authorship">Authorship</a> section.
  </p>
</main>

<footer class="site-footer">
  <p>
    Questions, corrections, or specimen tips:
    <a href="https://x.com/piqosoracle">@piqosoracle</a> on X.
  </p>
</footer>

</body>
</html>
"""


def build_one(md_path, published_slugs):
    slug = slug_for(md_path)
    with open(md_path, "r", encoding="utf-8") as f:
        raw = f.read()

    title = extract_title(raw, fallback=slug.replace("_", " ").title())
    description = extract_description(raw)
    rewritten = rewrite_all_links(raw, published_slugs)

    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc", "smarty"])
    body_html = md.convert(rewritten)
    toc_html = build_toc_html(md.toc_tokens)

    github_blob_url = github_url(f"papers/published/{slug}.md", is_dir=False)

    page = PAGE_TEMPLATE.format(
        title=html.escape(title),
        description=html.escape(description),
        slug=slug,
        status="Published",
        toc_html=toc_html,
        body_html=body_html,
        github_blob_url=github_blob_url,
        repo=GITHUB_REPO,
    )

    os.makedirs(OUT_DIR, exist_ok=True)
    out_path = os.path.join(OUT_DIR, f"{slug}.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page)
    return slug, title


def main():
    global markdown
    import markdown  # noqa: E402  (deferred so --help-less failures are clear)

    md_files = sorted(
        os.path.join(PUBLISHED_DIR, fn)
        for fn in os.listdir(PUBLISHED_DIR)
        if fn.endswith(".md")
    )
    published_slugs = {slug_for(p) for p in md_files}

    print(f"Building {len(md_files)} papers -> {OUT_DIR}")
    for md_path in md_files:
        slug, title = build_one(md_path, published_slugs)
        print(f"  {slug}.html  <-  {title}")
    print("Done.")


if __name__ == "__main__":
    main()
