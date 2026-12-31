#!/usr/bin/env python3
"""Build standalone, readable HTML pages for papers/published/*.md,
papers/drafts/*.md, protocols/*.md, case_studies/*.md, and docs/lay_bridge.md.

Why this exists: the docs/ site used to send every paper/protocol/case-study
click straight to github.com's own blob viewer -- not reader-friendly, and
on mobile it tends to hand off to the GitHub app instead of staying on the
site. This script renders each source file to self-contained preprint-style
HTML under docs/papers/, docs/drafts/, docs/protocols/, or docs/case_studies/
(one output dir per collection below), rewriting every in-body link so it
still resolves correctly from that new location: a link to another document
converted by this script (any collection, any direction) becomes a local
.html link; every other link (a paper's own supplementary subfolder,
external URLs) becomes an absolute github.com link so nothing breaks.

docs/lay_bridge.md gets the same treatment but isn't a COLLECTIONS batch: it
is a single reading-guide page that already lives at the docs/ root (a
sibling of index.html, not a directory of many documents), its own links are
already absolute github.com URLs rather than repo-relative paths, and its
output page (docs/lay_bridge.html) stays at that same root level. See
build_lay_bridge() below.

Usage: python3 docs/build_papers.py
Run again whenever any source collection (or lay_bridge.md) changes; it is
idempotent and regenerates every output file from scratch (no incremental
state). Everything is always rebuilt together, because papers link into
case_studies and vice versa, both papers/ subcollections link into each
other, and lay_bridge.md links into all four -- rebuilding only part of it
would leave those cross-links stale.
Pair with make_paper_pdfs.mjs to (re)generate the per-paper PDF downloads
after this script has run.
"""
import html
import os
import re
import subprocess
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GITHUB_REPO = "danofairanks/PIQOS---AI---Research-public-"
GITHUB_BRANCH = "Main"
SITE_URL = "https://danofairanks.github.io/PIQOS---AI---Research-public-"

COLLECTIONS = [
    {
        "source_rel": "papers/published",
        "out_rel": "papers",
        "status": "Published",
        "status_note": "",
        "back_link_anchor": "papers",
        "back_link_label": "All papers",
    },
    {
        "source_rel": "papers/drafts",
        "out_rel": "drafts",
        "status": "Draft",
        "status_note": (
            "Draft: may be revised or withdrawn without notice "
            "(see papers/README.md)."
        ),
        "back_link_anchor": "papers",
        "back_link_label": "All papers",
    },
    {
        "source_rel": "protocols",
        "out_rel": "protocols",
        "status": "Protocol",
        "status_note": "",
        "back_link_anchor": "protocols",
        "back_link_label": "All protocols",
    },
    {
        "source_rel": "case_studies",
        "out_rel": "case_studies",
        "status": "Case Study",
        "status_note": "",
        "back_link_anchor": "case-studies",
        "back_link_label": "All case studies",
    },
]

# Filenames to skip within a collection's source directory even though they
# end in .md -- index/explainer files, not documents this script converts.
SKIP_FILENAMES = {"README.md"}

SOURCE_TO_OUT = {col["source_rel"]: col["out_rel"] for col in COLLECTIONS}

LINK_RE = re.compile(r'\]\(\s*([^)\s]+)(\s+"[^"]*")?\s*\)')
H1_RE = re.compile(r'^#\s+(.+?)\s*$', re.MULTILINE)
STRIP_MD_RE = re.compile(r'[*_`]')


def slug_for(path):
    return os.path.splitext(os.path.basename(path))[0]


def github_url(repo_relative_path, is_dir):
    kind = "tree" if is_dir else "blob"
    return f"https://github.com/{GITHUB_REPO}/{kind}/{GITHUB_BRANCH}/{repo_relative_path}"


def build_slug_index():
    """Map every convertible paper's slug to where its output page will
    live, across both collections, so link rewriting can resolve a
    cross-collection reference (published <-> draft) as well as a
    same-collection one."""
    index = {}
    for col in COLLECTIONS:
        source_dir = os.path.join(REPO_ROOT, col["source_rel"])
        for fn in os.listdir(source_dir):
            if fn.endswith(".md") and fn not in SKIP_FILENAMES:
                index[slug_for(fn)] = col["out_rel"]
    return index


def rewrite_link(target, current_source_rel, current_out_rel, slug_index):
    """Resolve one markdown link target found inside a source file and
    return its replacement. target excludes the optional 'title' suffix
    and any surrounding quotes -- callers pass the raw captured URL/path
    only. current_source_rel/current_out_rel describe the file the link
    was found in (e.g. "papers/published" / "papers")."""
    if re.match(r'^[a-zA-Z][a-zA-Z0-9+.\-]*:', target):
        return target  # absolute URL (http, https, mailto, ...) -- leave as is
    if target.startswith("#"):
        return target  # in-page anchor -- leave as is (toc extension IDs it)

    path_part, _, fragment = target.partition("#")
    if not path_part:
        return target

    resolved = os.path.normpath(os.path.join(current_source_rel, path_part))
    resolved = resolved.replace(os.sep, "/")

    if resolved.endswith(".md") and any(
        resolved.startswith(col["source_rel"] + "/") for col in COLLECTIONS
    ):
        candidate_slug = slug_for(resolved)
        target_out_rel = slug_index.get(candidate_slug)
        # Guard against a same-named file outside the converted source dirs
        # (e.g. a companion evidence subfolder) matching by accident: only
        # treat it as converted if it actually resolves to one of the
        # source directories this script reads from.
        expected_dirs = {col["source_rel"] + "/" + candidate_slug + ".md" for col in COLLECTIONS}
        if target_out_rel is not None and resolved in expected_dirs:
            if target_out_rel == current_out_rel:
                new_target = f"{candidate_slug}.html"
            else:
                new_target = f"../{target_out_rel}/{candidate_slug}.html"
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


def rewrite_all_links(markdown_text, current_source_rel, current_out_rel, slug_index):
    def _sub(m):
        target, title = m.group(1), m.group(2) or ""
        new_target = rewrite_link(target, current_source_rel, current_out_rel, slug_index)
        return f"]({new_target}{title})"
    return LINK_RE.sub(_sub, markdown_text)


LAY_BRIDGE_BLOB_RE = re.compile(
    r"https://github\.com/" + re.escape(GITHUB_REPO) + r"/blob/" + re.escape(GITHUB_BRANCH)
    + r"/(" + "|".join(re.escape(col["source_rel"]) for col in COLLECTIONS) + r")"
    r"/([A-Za-z0-9_.-]+)\.md"
)


def rewrite_lay_bridge_links(markdown_text, slug_index):
    """lay_bridge.md links to other documents with full github.com/.../blob/
    URLs, not repo-relative markdown paths, so it needs its own rewriter
    rather than rewrite_link(). Its output page sits at the docs/ root
    (a sibling of papers/, protocols/, case_studies/), so a converted link
    needs no "../" -- same convention index.html itself already uses."""
    def _sub(m):
        source_rel, slug = m.group(1), m.group(2)
        out_rel = SOURCE_TO_OUT.get(source_rel)
        if out_rel is not None and slug_index.get(slug) == out_rel:
            return f"{out_rel}/{slug}.html"
        return m.group(0)
    return LAY_BRIDGE_BLOB_RE.sub(_sub, markdown_text)


DATE_PREFIX_RE = re.compile(r'^(\d{4}-\d{2}-\d{2})_')
VERSION_SUFFIX_RE = re.compile(r'_v(\d+)$')


def git_year(repo_relative_path):
    """Year of the source file's last commit, for the citation box's
    plain-text "vN.0, PIQOS AI Research (Public), <year>" clause -- derived
    rather than hardcoded so it can't silently go stale. None if git has no
    history for the path (e.g. not yet committed)."""
    try:
        result = subprocess.run(
            ["git", "log", "-1", "--format=%ad", "--date=format:%Y", "--", repo_relative_path],
            cwd=REPO_ROOT, capture_output=True, text=True, timeout=5,
        )
        return result.stdout.strip() or None
    except Exception:
        return None


def build_citation(title, slug, source_rel, page_url):
    """Plain-text citation string for the copy-paste box, adapted from the
    citation example already in this repo's own README.md Attribution
    section (Fairbanks, D. *Title*, vN.0, PIQOS AI Research (Public),
    year.) -- quotes instead of markdown-italics so the copied text is
    plain and portable, not markdown source. Papers/drafts/protocols are
    versioned (slug ends _vN): cite by version + year of last commit.
    Case studies are dated snapshots, not versions (slug starts
    <date>_): cite by that date instead -- it's already the citable unit
    the rest of the site keys case studies by."""
    date_match = DATE_PREFIX_RE.match(slug)
    version_match = VERSION_SUFFIX_RE.search(slug)
    if date_match:
        when_clause = f"PIQOS AI Research (Public), {date_match.group(1)}"
    elif version_match:
        year = git_year(f"{source_rel}/{slug}.md") or "2026"
        when_clause = f"v{version_match.group(1)}.0, PIQOS AI Research (Public), {year}"
    else:
        when_clause = "PIQOS AI Research (Public)"
    return f'Fairbanks, D. "{title}," {when_clause}. {page_url}'


CITE_BOX_TEMPLATE = """  <div class="cite-box">
    <p class="cite-label">Cite this work</p>
    <pre class="cite-text">{citation_text}</pre>
    <button type="button" class="btn-secondary cite-copy-btn">Copy citation</button>
    <script>
    (function() {{
      var box = document.currentScript.parentElement;
      var btn = box.querySelector(".cite-copy-btn");
      var pre = box.querySelector(".cite-text");
      btn.addEventListener("click", function() {{
        var text = pre.textContent;
        var done = function() {{
          var original = btn.textContent;
          btn.textContent = "Copied!";
          setTimeout(function() {{ btn.textContent = original; }}, 1500);
        }};
        if (navigator.clipboard && navigator.clipboard.writeText) {{
          navigator.clipboard.writeText(text).then(done);
        }} else {{
          var ta = document.createElement("textarea");
          ta.value = text;
          ta.style.position = "fixed";
          ta.style.opacity = "0";
          document.body.appendChild(ta);
          ta.select();
          document.execCommand("copy");
          document.body.removeChild(ta);
          done();
        }}
      }});
    }})();
    </script>
  </div>
"""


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
  Generated by docs/build_papers.py from {source_rel}/{slug}.md.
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
    <a class="back-link" href="../index.html#{back_link_anchor}">&larr; {back_link_label}</a>
    <span class="tag">{status}</span>
    <a class="btn" href="{slug}.pdf" download>Download PDF</a>
    <a class="btn-secondary" href="{github_blob_url}">View source on GitHub</a>
  </div>
{status_note_html}
  <div class="paper-toc">
    <details open>
      <summary>On this page</summary>
      {toc_html}
    </details>
  </div>

  <article class="paper-body">
{body_html}
  </article>

{cite_box_html}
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


def build_one(md_path, collection, slug_index):
    slug = slug_for(md_path)
    with open(md_path, "r", encoding="utf-8") as f:
        raw = f.read()

    title = extract_title(raw, fallback=slug.replace("_", " ").title())
    description = extract_description(raw)
    rewritten = rewrite_all_links(raw, collection["source_rel"], collection["out_rel"], slug_index)

    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc", "smarty"])
    body_html = md.convert(rewritten)
    toc_html = build_toc_html(md.toc_tokens)

    github_blob_url = github_url(f"{collection['source_rel']}/{slug}.md", is_dir=False)
    status_note_html = (
        f'  <p class="draft-note">{html.escape(collection["status_note"])}</p>\n'
        if collection["status_note"] else ""
    )

    page_url = f"{SITE_URL}/{collection['out_rel']}/{slug}.html"
    citation_text = build_citation(title, slug, collection["source_rel"], page_url)
    cite_box_html = CITE_BOX_TEMPLATE.format(citation_text=html.escape(citation_text))

    page = PAGE_TEMPLATE.format(
        title=html.escape(title),
        description=html.escape(description),
        slug=slug,
        source_rel=collection["source_rel"],
        status=collection["status"],
        status_note_html=status_note_html,
        back_link_anchor=collection["back_link_anchor"],
        back_link_label=collection["back_link_label"],
        toc_html=toc_html,
        body_html=body_html,
        cite_box_html=cite_box_html,
        github_blob_url=github_blob_url,
        repo=GITHUB_REPO,
    )

    out_dir = os.path.join(REPO_ROOT, "docs", collection["out_rel"])
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"{slug}.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page)
    return slug, title


LAY_BRIDGE_PAGE_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} -- PIQOS AI Research (Public)</title>
<meta name="description" content="{description}">
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="assets/paper.css">
<!--
  Generated by docs/build_papers.py from lay_bridge.md.
  Do not hand-edit -- edit the source file and re-run the build script.
-->
</head>
<body>

<header class="site-header">
  <div class="header-inner">
    <a class="site-title" href="index.html#top">PIQOS AI Research (Public)</a>
    <nav class="site-nav">
      <a href="index.html#papers">Papers</a>
      <a href="index.html#protocols">Protocols</a>
      <a href="index.html#tools">Tools</a>
      <a href="index.html#case-studies">Case Studies</a>
      <a href="scan.html">Scan a Paper</a>
      <a href="https://github.com/{repo}">Repository</a>
    </nav>
  </div>
</header>

<main id="top">
  <div class="paper-toolbar">
    <a class="back-link" href="index.html#top">&larr; Home</a>
    <span class="tag">Guide</span>
    <a class="btn" href="lay_bridge.pdf" download>Download PDF</a>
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

{cite_box_html}
  <p class="paper-footer-note">
    Rendered from <a href="{github_blob_url}">lay_bridge.md</a> in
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


def build_lay_bridge(slug_index):
    md_path = os.path.join(REPO_ROOT, "docs", "lay_bridge.md")
    with open(md_path, "r", encoding="utf-8") as f:
        raw = f.read()

    title = extract_title(raw, fallback="Reading Guide")
    description = extract_description(raw)
    rewritten = rewrite_lay_bridge_links(raw, slug_index)

    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc", "smarty"])
    body_html = md.convert(rewritten)
    toc_html = build_toc_html(md.toc_tokens)

    github_blob_url = github_url("docs/lay_bridge.md", is_dir=False)

    filed_match = re.search(r'Filed (\d{4}-\d{2}-\d{2})', raw)
    page_url = f"{SITE_URL}/lay_bridge.html"
    when_clause = f"PIQOS AI Research (Public), {filed_match.group(1)}" if filed_match else "PIQOS AI Research (Public)"
    citation_text = f'Fairbanks, D. "{title}," {when_clause}. {page_url}'
    cite_box_html = CITE_BOX_TEMPLATE.format(citation_text=html.escape(citation_text))

    page = LAY_BRIDGE_PAGE_TEMPLATE.format(
        title=html.escape(title),
        description=html.escape(description),
        toc_html=toc_html,
        body_html=body_html,
        cite_box_html=cite_box_html,
        github_blob_url=github_blob_url,
        repo=GITHUB_REPO,
    )

    out_path = os.path.join(REPO_ROOT, "docs", "lay_bridge.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page)
    return title


def main():
    global markdown
    import markdown  # noqa: E402  (deferred so --help-less failures are clear)

    slug_index = build_slug_index()

    for col in COLLECTIONS:
        source_dir = os.path.join(REPO_ROOT, col["source_rel"])
        md_files = sorted(
            os.path.join(source_dir, fn)
            for fn in os.listdir(source_dir)
            if fn.endswith(".md") and fn not in SKIP_FILENAMES
        )
        out_dir = os.path.join(REPO_ROOT, "docs", col["out_rel"])
        print(f"Building {len(md_files)} from {col['source_rel']} -> docs/{col['out_rel']}")
        for md_path in md_files:
            slug, title = build_one(md_path, col, slug_index)
            print(f"  {slug}.html  <-  {title}")

    print("Building docs/lay_bridge.md -> docs/lay_bridge.html")
    title = build_lay_bridge(slug_index)
    print(f"  lay_bridge.html  <-  {title}")

    print("Done.")


if __name__ == "__main__":
    main()
