#!/usr/bin/env python3
"""Turn standalone external links in posts into metadata preview cards."""

from __future__ import annotations

import concurrent.futures
import hashlib
from functools import lru_cache
import html
from html.parser import HTMLParser
import ipaddress
import json
import os
import re
import socket
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urljoin, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
POSTS = ROOT / "_posts"
CACHE_PATH = ROOT / "_data" / "link_preview_cache.json"
USER_AGENT = "Mozilla/5.0 (compatible; JeusLogLinkPreview/1.0; +https://jeus1998.github.io/)"
SUCCESS_TTL_DAYS = 180
FAILURE_TTL_HOURS = 24
MAX_HTML_BYTES = 1_000_000
MAX_IMAGE_BYTES = 4_000_000
MAX_REDIRECTS = 5
PREVIEW_IMAGES = ROOT / "assets" / "images" / "link-previews"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, file, code, msg, headers, new_url):
        return None


@lru_cache(maxsize=512)
def public_host(host: str, port: int) -> bool:
    try:
        ip = ipaddress.ip_address(host)
        return ip.is_global
    except ValueError:
        try:
            addresses = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
            return bool(addresses) and all(ipaddress.ip_address(item[4][0]).is_global for item in addresses)
        except (OSError, socket.gaierror):
            return False


def public_url(value: str) -> bool:
    try:
        parsed = urlparse(value)
        host = (parsed.hostname or "").rstrip(".").lower()
        if parsed.scheme not in {"http", "https"} or not host or parsed.username or parsed.password:
            return False
        if host == "localhost" or host.endswith((".localhost", ".local", ".internal", ".test", ".invalid", ".example")):
            return False
        return public_host(host, parsed.port or (443 if parsed.scheme == "https" else 80))
    except ValueError:
        return False


class MetadataParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.meta: dict[str, str] = {}
        self.in_title = False
        self.title_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {k.lower(): (v or "") for k, v in attrs}
        if tag.lower() == "meta":
            name = (values.get("property") or values.get("name") or values.get("itemprop") or "").lower()
            content = values.get("content", "").strip()
            if name and content:
                self.meta.setdefault(name, content)
        elif tag.lower() == "title":
            self.in_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self.in_title = False

    def handle_data(self, data: str) -> None:
        if self.in_title and data.strip():
            self.title_parts.append(data.strip())


def clean(value: str, limit: int) -> str:
    return re.sub(r"\s+", " ", html.unescape(value)).strip()[:limit]


def response_body(url: str) -> tuple[str, str] | None:
    current = url
    opener = build_opener(NoRedirect())
    for _ in range(MAX_REDIRECTS + 1):
        if not public_url(current):
            return None
        request = Request(current, headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.1"})
        try:
            response = opener.open(request, timeout=12)
        except HTTPError as exc:
            if exc.code in {301, 302, 303, 307, 308}:
                location = exc.headers.get("Location")
                if not location:
                    return None
                current = urljoin(current, location)
                continue
            return None
        except (URLError, TimeoutError, OSError):
            return None
        with response:
            content_type = response.headers.get("Content-Type", "").lower()
            if "html" not in content_type and "xhtml" not in content_type:
                return None
            source = response.read(MAX_HTML_BYTES)
            charset = response.headers.get_content_charset() or "utf-8"
            return source.decode(charset, errors="replace"), response.geturl()
    return None


def download_preview_image(url: str) -> str:
    if not public_url(url):
        return ""
    current = url
    opener = build_opener(NoRedirect())
    for _ in range(MAX_REDIRECTS + 1):
        if not public_url(current):
            return ""
        request = Request(current, headers={"User-Agent": USER_AGENT,
                                            "Accept": "image/avif,image/webp,image/png,image/jpeg,image/gif;q=0.9,*/*;q=0.1"})
        try:
            response = opener.open(request, timeout=12)
        except HTTPError as exc:
            if exc.code in {301, 302, 303, 307, 308}:
                location = exc.headers.get("Location")
                if not location:
                    return ""
                current = urljoin(current, location)
                continue
            return ""
        except (URLError, TimeoutError, OSError):
            return ""
        with response:
            mime = response.headers.get_content_type().lower()
            ext = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp",
                   "image/gif": ".gif", "image/avif": ".avif"}.get(mime)
            if not ext:
                return ""
            data = response.read(MAX_IMAGE_BYTES + 1)
            if not data or len(data) > MAX_IMAGE_BYTES:
                return ""
            digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:24]
            PREVIEW_IMAGES.mkdir(parents=True, exist_ok=True)
            target = PREVIEW_IMAGES / f"{digest}{ext}"
            if not target.exists():
                target.write_bytes(data)
            return f"/assets/images/link-previews/{target.name}"
    return ""


def fetch_metadata(url: str) -> dict[str, str] | None:
    parsed = urlparse(url)
    if parsed.hostname in {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be", "www.youtube-nocookie.com"}:
        try:
            endpoint = "https://www.youtube.com/oembed?" + urlencode({"url": url, "format": "json"})
            request = Request(endpoint, headers={"User-Agent": USER_AGENT})
            with build_opener(NoRedirect()).open(request, timeout=12) as response:
                data = json.loads(response.read(100_000).decode("utf-8"))
            title = clean(data.get("title", ""), 240)
            image = data.get("thumbnail_url", "")
            if title:
                return {"title": title, "description": clean(data.get("author_name", ""), 400),
                        "image": image if public_url(image) else "", "site": "YouTube"}
        except (HTTPError, URLError, TimeoutError, OSError, ValueError):
            return None

    result = response_body(url)
    if not result:
        return None
    source, final_url = result
    parser = MetadataParser()
    try:
        parser.feed(source)
    except Exception:
        pass
    tags = parser.meta
    title = clean(tags.get("og:title") or tags.get("twitter:title") or tags.get("title") or " ".join(parser.title_parts), 240)
    description = clean(tags.get("og:description") or tags.get("twitter:description") or tags.get("description") or "", 480)
    image_value = tags.get("og:image:secure_url") or tags.get("og:image") or tags.get("twitter:image") or ""
    image = urljoin(final_url, image_value) if image_value else ""
    if not title and not description and not image:
        return None
    site = clean(tags.get("og:site_name") or urlparse(final_url).hostname or "", 100)
    return {"title": title, "description": description, "image": image if image and public_url(image) else "", "site": site}


def load_cache() -> dict[str, dict]:
    if not CACHE_PATH.exists():
        return {}
    try:
        data = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def save_cache(cache: dict[str, dict]) -> None:
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def cache_fresh(entry: dict, now: datetime) -> bool:
    try:
        created = datetime.fromisoformat(entry["fetched_at"])
        ttl = timedelta(days=SUCCESS_TTL_DAYS) if entry.get("metadata") else timedelta(hours=FAILURE_TTL_HOURS)
        return now - created < ttl
    except (KeyError, TypeError, ValueError):
        return False


def get_metadata(url: str, cache: dict[str, dict], force: bool = False) -> dict[str, str] | None:
    now = datetime.now(timezone.utc)
    if not force and url in cache and cache_fresh(cache[url], now):
        metadata = cache[url].get("metadata")
        if metadata and "image_local" not in metadata:
            metadata["image_local"] = download_preview_image(metadata.get("image", "")) if metadata.get("image") else ""
        return metadata
    metadata = fetch_metadata(url)
    if metadata:
        metadata["image_local"] = download_preview_image(metadata.get("image", "")) if metadata.get("image") else ""
    cache[url] = {"fetched_at": now.isoformat(), "metadata": metadata}
    return metadata


def escape_attr(value: str) -> str:
    return html.escape(value, quote=True)


def card(url: str, metadata: dict[str, str]) -> str:
    title = clean(metadata.get("title", ""), 240)
    description = clean(metadata.get("description", ""), 480)
    image = metadata.get("image_local") or metadata.get("image", "")
    site = clean(metadata.get("site", "") or urlparse(url).hostname or "", 100)
    if not title and not description and not image:
        return f"[{url}]({url})"
    image_html = f'<span class="link-preview-image"><img src="{escape_attr(image)}" alt="" loading="lazy" decoding="async"></span>' if image else '<span class="link-preview-image link-preview-image-empty" aria-hidden="true"></span>'
    details = [f'<span class="link-preview-title">{html.escape(title or site)}</span>']
    if description:
        details.append(f'<span class="link-preview-description">{html.escape(description)}</span>')
    details.append(f'<span class="link-preview-site">{html.escape(site)}</span>')
    return (f'<a class="link-preview-card" href="{escape_attr(url)}" target="_blank" rel="noopener noreferrer">'
            f'{image_html}<span class="link-preview-content">{"".join(details)}</span></a>')


MARKDOWN_URL = re.compile(r"^\[([^\]]+)\]\((https?://[^)]+)\)$")
PLAIN_URL = re.compile(r"^https?://\S+$")
CARD_HREF = re.compile(r'<a\s+class="link-preview-card"\s+href="([^"]+)"')


def standalone_url(line: str) -> str | None:
    text = line.strip()
    match = MARKDOWN_URL.fullmatch(text)
    if match and match.group(1) == match.group(2):
        return match.group(2)
    if PLAIN_URL.fullmatch(text):
        return text.rstrip(".,;:!?")
    return None


def replace_standalone_links(body: str, cache: dict[str, dict], force: bool = False) -> tuple[str, int]:
    output: list[str] = []
    in_fence = False
    fence = ""
    replaced = 0
    for line in body.splitlines():
        fence_match = re.match(r"^\s*(`{3,}|~{3,})", line)
        if fence_match:
            mark = fence_match.group(1)[0]
            if not in_fence:
                in_fence, fence = True, mark
            elif mark == fence:
                in_fence, fence = False, ""
            output.append(line)
            continue
        if in_fence:
            output.append(line)
            continue
        if "link-preview-card" in line:
            match = CARD_HREF.search(line)
            if not match:
                output.append(line)
                continue
            url = html.unescape(match.group(1))
            metadata = get_metadata(url, cache, force)
            replacement = card(url, metadata) if metadata else f"[{url}]({url})"
            output.append(replacement)
            replaced += bool(metadata)
            continue
        url = standalone_url(line)
        if not url or not public_url(url):
            output.append(line)
            continue
        metadata = get_metadata(url, cache, force)
        output.append(card(url, metadata) if metadata else line)
        if metadata:
            replaced += 1
    rewritten = "\n".join(output)
    if body.endswith("\n") and not rewritten.endswith("\n"):
        rewritten += "\n"
    return rewritten, replaced


def post_body(text: str) -> tuple[str, str, str, str] | None:
    match = re.match(r"\A(---\r?\n.*?\r?\n---\r?\n)(.*)\Z", text, re.S)
    if not match:
        return None
    header, body = match.groups()
    raw_start, raw_end = "{% raw %}", "{% endraw %}"
    if body.startswith(raw_start) and raw_end in body:
        begin = len(raw_start)
        end = body.rfind(raw_end)
        return header, body[:begin], body[begin:end], body[end:]
    return header, "", body, ""


def update_existing_posts(force: bool = False) -> tuple[int, int, int]:
    cache = load_cache()
    files = 0
    cards = 0
    urls = set()
    entries: list[tuple[Path, str, str, str, str]] = []
    for path in POSTS.glob("*.md"):
        text = path.read_text(encoding="utf-8")
        parsed = post_body(text)
        if not parsed:
            continue
        header, prefix, body, suffix = parsed
        entries.append((path, header, prefix, body, suffix))
        in_fence = False
        for line in body.splitlines():
            if re.match(r"^\s*(`{3,}|~{3,})", line):
                in_fence = not in_fence
                continue
            url = standalone_url(line) if not in_fence else None
            if url and public_url(url):
                urls.add(url)

    now = datetime.now(timezone.utc)
    missing = [url for url in urls if force or url not in cache or not cache_fresh(cache[url], now)]
    print(f"Found {len(urls)} unique standalone public links; fetching {len(missing)} uncached/outdated URLs.", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as executor:
        futures = {executor.submit(fetch_metadata, url): url for url in missing}
        for future in concurrent.futures.as_completed(futures):
            url = futures[future]
            try:
                metadata = future.result()
            except Exception as exc:
                print(f"Metadata fetch failed for {urlparse(url).hostname}: {type(exc).__name__}", flush=True)
                metadata = None
            cache[url] = {"fetched_at": now.isoformat(), "metadata": metadata}

    image_urls = {entry["metadata"].get("image", "") for entry in cache.values()
                  if entry.get("metadata") and entry["metadata"].get("image")
                  and "image_local" not in entry["metadata"]}
    if image_urls:
        print(f"Caching {len(image_urls)} link preview image(s) in the blog repository.", flush=True)
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as executor:
            image_futures = {executor.submit(download_preview_image, url): url for url in image_urls}
            for future in concurrent.futures.as_completed(image_futures):
                image = image_futures[future]
                try:
                    local = future.result()
                except Exception as exc:
                    print(f"Preview image fetch failed: {type(exc).__name__}", flush=True)
                    local = ""
                for entry in cache.values():
                    metadata = entry.get("metadata")
                    if metadata and metadata.get("image") == image:
                        metadata["image_local"] = local

    for path, header, prefix, body, suffix in entries:
        rewritten, count = replace_standalone_links(body, cache)
        cards += count
        if rewritten != body:
            path.write_text(header + prefix + rewritten + suffix, encoding="utf-8")
            files += 1
    save_cache(cache)
    return files, cards, len(urls)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="refresh metadata even when cache is fresh")
    args = parser.parse_args()
    changed, cards, unique = update_existing_posts(force=args.force)
    print(f"Updated {changed} posts with {cards} link cards ({unique} unique links checked).", flush=True)
