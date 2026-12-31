#!/usr/bin/env node
// Generate a downloadable PDF for every docs/papers/, docs/drafts/,
// docs/protocols/, and docs/case_studies/ <slug>.html page, plus the
// root-level docs/lay_bridge.html reading guide, all built by
// build_papers.py. Run build_papers.py first (this script expects its
// output to already exist); run this again whenever that output changes.
//
// Renders each page in headless Chromium under print media -- same CSS rule
// that hides the site's nav/toolbar for an actual browser print -- so the
// PDF is the paper itself, not a screenshot of the web chrome.
//
// Usage: node docs/make_paper_pdfs.mjs

import http from "node:http";
import fs from "node:fs";
import fs_promises from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

// playwright is resolved via CommonJS require() rather than a static ESM
// import: this environment's playwright package lives in a global
// node_modules directory that Node's CJS resolver finds but the ESM
// resolver does not (no local package.json/node_modules in this repo).
const { chromium } = createRequire(import.meta.url)("playwright");

const DOCS_DIR = path.dirname(fileURLToPath(import.meta.url));
const COLLECTIONS = ["papers", "drafts", "protocols", "case_studies"];
const PORT = 8972;

const MIME = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript" };

function startServer() {
  const server = http.createServer((req, res) => {
    const reqPath = decodeURIComponent(req.url.split("?")[0]);
    const filePath = path.join(DOCS_DIR, reqPath);
    if (!filePath.startsWith(DOCS_DIR)) {
      res.writeHead(403);
      res.end();
      return;
    }
    fs.readFile(filePath, (err, data) => {
      if (err) {
        res.writeHead(404);
        res.end();
        return;
      }
      const ext = path.extname(filePath);
      res.writeHead(200, { "Content-Type": MIME[ext] || "application/octet-stream" });
      res.end(data);
    });
  });
  return new Promise((resolve) => server.listen(PORT, "127.0.0.1", () => resolve(server)));
}

async function main() {
  const server = await startServer();
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.emulateMedia({ media: "print" });

  for (const collection of COLLECTIONS) {
    const dir = path.join(DOCS_DIR, collection);
    const htmlFiles = (await fs_promises.readdir(dir)).filter((f) => f.endsWith(".html"));
    htmlFiles.sort();
    console.log(`Rendering ${htmlFiles.length} PDFs -> docs/${collection}`);

    for (const fn of htmlFiles) {
      const slug = fn.replace(/\.html$/, "");
      const url = `http://127.0.0.1:${PORT}/${collection}/${fn}`;
      await page.goto(url, { waitUntil: "networkidle" });
      await page.pdf({
        path: path.join(dir, `${slug}.pdf`),
        format: "A4",
        printBackground: true,
        margin: { top: "20mm", bottom: "20mm", left: "18mm", right: "18mm" },
      });
      console.log(`  ${slug}.pdf`);
    }
  }

  console.log("Rendering 1 PDF -> docs/lay_bridge.pdf");
  await page.goto(`http://127.0.0.1:${PORT}/lay_bridge.html`, { waitUntil: "networkidle" });
  await page.pdf({
    path: path.join(DOCS_DIR, "lay_bridge.pdf"),
    format: "A4",
    printBackground: true,
    margin: { top: "20mm", bottom: "20mm", left: "18mm", right: "18mm" },
  });
  console.log("  lay_bridge.pdf");

  await browser.close();
  server.close();
  console.log("Done.");
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
