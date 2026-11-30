#!/usr/bin/env python3
"""
fetch_urls_bs4.py

Fetches each URL in a text file and converts the main content to
clean-ish Markdown using only `requests` + `beautifulsoup4` (with
Python's built-in html.parser -- no lxml, no trafilatura, no
dependency headaches).

Strips out <script>, <style>, <nav>, <header>, <footer>, and common
boilerplate containers, then walks the remaining content converting:
  - h1-h6      -> # ## ### etc.
  - p          -> plain paragraph text
  - ul/ol > li -> - bullet / 1. numbered
  - a          -> [text](href)
  - table      -> markdown table (best-effort)

Usage:
    python fetch_urls_bs4.py WSU-URLs.txt -o fetched_data

Requires:
    pip install requests beautifulsoup4
"""

import argparse
import os
import re
import sys
import time
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup, NavigableString, Tag

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}

# Tags to remove outright before extraction
REMOVE_TAGS = ["script", "style", "noscript", "nav", "header", "footer", "svg", "form"]

# CSS selectors for common boilerplate containers (adjust per site if needed)
REMOVE_SELECTORS = [
    ".mega-footer",
    "#main-navigation",
    ".skip-link",
    ".breadcrumb",
    "[class*='cookie']",
    "[id*='cookie']",
]


def slugify(url: str) -> str:
    parsed = urlparse(url)
    path = f"{parsed.netloc}{parsed.path}"
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", path).strip("-")
    return slug or "index"


def fetch_html(url: str, timeout: int = 20) -> str:
    resp = requests.get(url, headers=HEADERS, timeout=timeout)
    resp.raise_for_status()
    resp.encoding = resp.apparent_encoding or resp.encoding
    return resp.text


def clean_soup(soup: BeautifulSoup) -> BeautifulSoup:
    for tag_name in REMOVE_TAGS:
        for el in soup.find_all(tag_name):
            el.decompose()
    for selector in REMOVE_SELECTORS:
        for el in soup.select(selector):
            el.decompose()
    return soup


def table_to_markdown(table: Tag) -> str:
    rows = table.find_all("tr")
    if not rows:
        return ""
    md_rows = []
    for i, row in enumerate(rows):
        cells = row.find_all(["th", "td"])
        cell_texts = [" ".join(c.get_text(strip=True).split()) for c in cells]
        if not any(cell_texts):
            continue
        md_rows.append("| " + " | ".join(cell_texts) + " |")
        if i == 0:
            md_rows.append("| " + " | ".join(["---"] * len(cell_texts)) + " |")
    return "\n".join(md_rows)


def node_to_markdown(node, base_url: str, depth: int = 0) -> list:
    """Recursively walk the DOM and emit markdown-ish lines."""
    lines = []

    for child in node.children:
        if isinstance(child, NavigableString):
            text = str(child).strip()
            if text:
                lines.append(text)
            continue

        if not isinstance(child, Tag):
            continue

        name = child.name

        if name in ("h1", "h2", "h3", "h4", "h5", "h6"):
            level = int(name[1])
            text = child.get_text(strip=True)
            if text:
                lines.append(f"\n{'#' * level} {text}\n")

        elif name == "p":
            text = " ".join(child.get_text(" ", strip=True).split())
            if text:
                lines.append(text + "\n")

        elif name in ("ul", "ol"):
            for j, li in enumerate(child.find_all("li", recursive=False), 1):
                bullet = "-" if name == "ul" else f"{j}."
                text = " ".join(li.get_text(" ", strip=True).split())
                if text:
                    lines.append(f"{bullet} {text}")
            lines.append("")

        elif name == "a":
            text = child.get_text(strip=True)
            href = child.get("href", "")
            if text and href:
                full_href = urljoin(base_url, href)
                lines.append(f"[{text}]({full_href})")
            elif text:
                lines.append(text)

        elif name == "table":
            md_table = table_to_markdown(child)
            if md_table:
                lines.append("\n" + md_table + "\n")

        elif name in ("br",):
            lines.append("")

        elif name in ("div", "section", "article", "main", "ul", "li", "span",
                      "main", "body", "html", "figure", "figcaption"):
            # Recurse into structural containers not handled above
            lines.extend(node_to_markdown(child, base_url, depth + 1))

        else:
            # Fallback: recurse for anything else (e.g., <strong>, <em>, <td> wrappers)
            lines.extend(node_to_markdown(child, base_url, depth + 1))

    return lines


def html_to_markdown(html: str, url: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    soup = clean_soup(soup)

    main = soup.find("main") or soup.find(id="main-content") or soup.body or soup
    lines = node_to_markdown(main, url)

    # Deduplicate consecutive blank lines
    cleaned = []
    blank_run = 0
    for line in lines:
        if line == "":
            blank_run += 1
            if blank_run > 1:
                continue
        else:
            blank_run = 0
        cleaned.append(line)

    return "\n".join(cleaned).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url_file", help="Path to text file with one URL per line")
    parser.add_argument("-o", "--outdir", default="fetched_data", help="Output directory")
    parser.add_argument("--delay", type=float, default=1.0, help="Seconds between requests")
    args = parser.parse_args()

    os.makedirs(args.outdir, exist_ok=True)

    with open(args.url_file, "r", encoding="utf-8") as f:
        urls = [line.strip() for line in f if line.strip()]

    combined_path = os.path.join(args.outdir, "_combined.md")
    with open(combined_path, "w", encoding="utf-8") as combined:
        for i, url in enumerate(urls, 1):
            print(f"[{i}/{len(urls)}] Fetching {url}")
            try:
                html = fetch_html(url)
            except requests.RequestException as e:
                print(f"  ERROR fetching {url}: {e}", file=sys.stderr)
                continue

            markdown = html_to_markdown(html, url)
            if not markdown.strip():
                print(f"  WARNING: no content extracted for {url}", file=sys.stderr)

            slug = slugify(url)
            out_path = os.path.join(args.outdir, f"{slug}.md")
            with open(out_path, "w", encoding="utf-8") as out:
                out.write(f"# Source: {url}\n\n{markdown}")

            combined.write(f"\n\n---\n\n# Source: {url}\n\n{markdown}\n")

            print(f"  Saved -> {out_path} ({len(markdown)} chars)")
            time.sleep(args.delay)

    print(f"\nDone. Combined output: {combined_path}")


if __name__ == "__main__":
    main()