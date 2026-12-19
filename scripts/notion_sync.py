#!/usr/bin/env python3
"""Mirror a Notion page tree into Jekyll posts and categories."""

from __future__ import annotations

import json
from html import escape as html_escape
import mimetypes
import os
import re
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import requests
import link_previews

ROOT_ID = os.environ.get("NOTION_ROOT_PAGE_ID", "d19bec251d44498c8c53ac994966d82d")
DAILY_ID = "43a7d6692ca88062a364e82d1b17d631"
BLOG_ROOTS = {ROOT_ID.replace("-", ""), DAILY_ID}
PAGE_ID = os.environ.get("NOTION_PAGE_ID", "").strip()
PAGE_IDS = os.environ.get("NOTION_PAGE_IDS", "").strip()
REPAIR_COLLISIONS = os.environ.get("NOTION_REPAIR_COLLISIONS", "").lower() in {"1", "true", "yes"}
FORCE_FULL_REFRESH = os.environ.get("NOTION_FORCE_FULL_REFRESH", "").lower() in {"1", "true", "yes"}
VERIFY_ALL = FORCE_FULL_REFRESH or os.environ.get("NOTION_VERIFY_ALL") == "true"
COLLISION_OFFSET = max(0, int(os.environ.get("NOTION_COLLISION_OFFSET", "0") or "0"))
COLLISION_BATCH_SIZE = 25
PAGE_ID_TOKENS = [value for value in re.split(r"[\s,;]+", PAGE_IDS) if value]
if PAGE_ID:
    PAGE_ID_TOKENS.append(PAGE_ID)
EXACT_PAGE_IDS = {value[1:].replace("-", "") for value in PAGE_ID_TOKENS if value.startswith("!")}
SELECTED_PAGE_IDS = list(dict.fromkeys(value.removeprefix("!").replace("-", "") for value in PAGE_ID_TOKENS))
TOKEN = os.environ["NOTION_API_KEY"]
API = "https://api.notion.com/v1"
VERSION = "2022-06-28"
ROOT = Path(__file__).resolve().parents[1]
POSTS = ROOT / "_posts"
CATEGORIES = ROOT / "_blog_categories"
MEDIA = ROOT / "assets/images/notion"
STATE_FILE = ROOT / "_data/notion_sync_state.json"
SESSION = requests.Session()
SESSION.headers.update({"Authorization": f"Bearer {TOKEN}", "Notion-Version": VERSION})
LINK_PREVIEW_CACHE = link_previews.load_cache()
last_request_start = 0.0


def pace_request() -> None:
    """Count network time towards the interval between Notion requests."""
    global last_request_start
    remaining = last_request_start + 0.35 - time.monotonic()
    if remaining > 0:
        time.sleep(remaining)
    last_request_start = time.monotonic()


def api(path: str, params: dict | None = None) -> dict:
    for attempt in range(6):
        pace_request()
        try:
            response = SESSION.get(f"{API}/{path}", params=params, timeout=60)
        except (requests.ConnectionError, requests.Timeout) as exc:
            if attempt == 5:
                raise
            delay = min(2 ** attempt, 30)
            print(f"Notion API request interrupted ({type(exc).__name__}); retrying in {delay}s.", flush=True)
            time.sleep(delay)
            continue
        if response.status_code == 429 or response.status_code >= 500:
            if attempt == 5:
                response.raise_for_status()
            delay = int(response.headers.get("Retry-After", str(min(2 ** attempt, 30))))
            print(f"Temporary Notion API response {response.status_code}; retrying in {delay}s.", flush=True)
            time.sleep(delay)
            continue
        response.raise_for_status()
        return response.json()
    raise RuntimeError(f"Notion rate limit persisted for {path}")


def search_pages() -> list[dict]:
    """Read the lightweight page index without downloading page block bodies."""
    result: list[dict] = []
    cursor = None
    while True:
        # Absence from search does not imply deletion.
        payload: dict = {"filter": {"property": "object", "value": "page"}, "page_size": 100}
        if cursor:
            payload["start_cursor"] = cursor
        for attempt in range(6):
            pace_request()
            response = SESSION.post(f"{API}/search", json=payload, timeout=60)
            if response.status_code == 429 or response.status_code >= 500:
                if attempt == 5:
                    response.raise_for_status()
                time.sleep(int(response.headers.get("Retry-After", str(min(2 ** attempt, 30)))))
                continue
            response.raise_for_status()
            data = response.json()
            break
        if data.get("request_status", {}).get("incomplete_reason"):
            raise RuntimeError(f"Notion returned an incomplete page index ({data['request_status']['incomplete_reason']}); refusing sync and deletion.")
        result.extend(data.get("results", []))
        if not data.get("has_more"):
            return result
        cursor = data.get("next_cursor")


def page_parent_id(page: dict) -> str:
    parent = page.get("parent", {})
    for key in ("page_id", "database_id", "data_source_id"):
        if parent.get(key):
            return parent[key].replace("-", "")
    return ""


def trashed(page: dict) -> bool:
    return bool(page.get("archived") or page.get("in_trash"))


class PageTrashed(Exception):
    """Only raised when Notion explicitly confirms a deletion."""


def page_blocks(page_id: str) -> list[dict]:
    try:
        return children(page_id)
    except requests.HTTPError as exc:
        if exc.response is not None and exc.response.status_code == 404:
            page = api(f"pages/{page_id}")
            if trashed(page):
                raise PageTrashed(page_id) from exc
        raise


def scan_inventory(old_pages: dict[str, dict]) -> tuple[dict, dict]:
    """Verify siblings together. Never assume an absent page was deleted."""
    started = time.monotonic()
    pages = {page["id"].replace("-", ""): page for page in search_pages() if not trashed(page)}
    known = set(old_pages) | BLOG_ROOTS
    missing = known - pages.keys()
    direct = set(known) if VERIFY_ALL else known.intersection(SELECTED_PAGE_IDS)
    orders = {}
    print(f"Notion scan: {len(missing)} known IDs absent from search, verify_all={VERIFY_ALL}.", flush=True)

    # Read every known branch, even when its own edit time is unchanged.
    # The saved tree promotes 일상 to a root, so verify both roots separately.
    if missing or VERIFY_ALL:
        direct.update(BLOG_ROOTS)
        for parent_id, parent in old_pages.items():
            if not parent.get("children") and parent_id not in BLOG_ROOTS:
                continue
            try:
                blocks = page_blocks(parent_id)
            except PageTrashed:
                direct.add(parent_id)
                continue
            order = []
            for block in blocks:
                if block.get("type") != "child_page" or trashed(block):
                    continue
                child_id = block["id"].replace("-", "")
                order.append(child_id)
                previous = old_pages.get(child_id)
                if not previous or child_id in direct:
                    continue
                # A child_page block carries the page ID, title and edit time,
                # but not its icon. Only reuse the icon on an exact match.
                if (previous.get("parent_id") != parent_id
                        or not block.get("last_edited_time")
                        or previous.get("last_edited_time") != block["last_edited_time"]
                        or previous.get("title") != page_title(block)):
                    direct.add(child_id)
                elif child_id not in pages:
                    pages[child_id] = {**block, "parent": {"page_id": parent_id},
                                       "icon": {"type": "emoji", "emoji": previous.get("icon", "")}}
            orders[parent_id] = order
            direct.update(set(parent.get("children", [])) - set(order))

    direct.update(known - pages.keys())
    batched = len(missing - direct)
    for page_id in sorted(direct):
        pages.pop(page_id, None)
        try:
            page = api(f"pages/{page_id}")
        except requests.HTTPError as exc:
            if exc.response is not None and exc.response.status_code == 404 and page_id not in old_pages:
                continue
            raise
        if not trashed(page):
            pages[page_id] = page
    print(f"Notion scan: {len(orders)} parent lists, {batched} missing IDs matched in lists, "
          f"{len(direct)} individual checks in {time.monotonic() - started:.1f}s.", flush=True)
    return pages, orders


def build_page_index(old_pages: dict[str, dict]) -> tuple[dict, dict]:
    pages, orders = scan_inventory(old_pages)
    root_id = ROOT_ID.replace("-", "")

    # The fallback scan can take minutes. Reconcile changes and read their
    # blocks before touching published files, including changes during the scan.
    prepared = {}
    for attempt in range(4):
        try:
            index = order_page_index(old_pages, pages, orders)
            if not old_pages:
                return index, prepared
            changed_during_scan = False
            for page_id, item in index.items():
                previous = old_pages.get(page_id)
                if previous is not None and not page_changed(previous, item):
                    continue
                if page_id in prepared:
                    continue
                page = api(f"pages/{page_id}")
                if trashed(page):
                    raise PageTrashed(page_id)
                if (page_parent_id(page) != page_parent_id(pages[page_id])
                        or page.get("last_edited_time") != item["last_edited_time"]):
                    pages[page_id] = page
                    changed_during_scan = True
                blocks = page_blocks(page_id)
                current_order = child_page_ids(blocks)
                if current_order != orders.get(page_id, item["children"]):
                    orders[page_id] = current_order
                    changed_during_scan = True
                prepared[page_id] = (page, blocks)
            if changed_during_scan:
                continue
            return index, prepared
        except PageTrashed as exc:
            removed_id = exc.args[0]
            if removed_id == root_id or attempt == 3:
                raise
            print(f"Page {removed_id} was trashed during sync; rebuilding its parent links.", flush=True)
            parent_id = page_parent_id(pages.pop(removed_id))
            prepared.pop(removed_id, None)
            orders.pop(removed_id, None)
            orders.pop(parent_id, None)
            if parent_id in pages:
                parent = api(f"pages/{parent_id}")
                if trashed(parent):
                    pages.pop(parent_id)
                else:
                    pages[parent_id] = parent
                prepared.pop(parent_id, None)
    raise RuntimeError("Notion tree did not stabilize.")


def page_changed(previous: dict, item: dict) -> bool:
    return previous.get("imported", False) and any(
        previous.get(key) != item.get(key)
        for key in ("parent_id", "last_edited_time", "title", "children"))


def child_page_ids(blocks: list[dict]) -> list[str]:
    return [b["id"].replace("-", "") for b in blocks if b.get("type") == "child_page" and not trashed(b)]


def order_page_index(old_pages: dict, pages: dict, orders: dict) -> dict[str, dict]:
    root_id = ROOT_ID.replace("-", "")
    if root_id not in pages:
        raise RuntimeError("Study Record root is missing from the Notion integration's page index; refusing to sync or delete posts.")

    children_by_parent: dict[str, list[str]] = {}
    for page_id, page in pages.items():
        parent_id = page_parent_id(page)
        if parent_id:
            children_by_parent.setdefault(parent_id, []).append(page_id)

    # New children can appear in blocks before search catches up. Follow
    # these links only from within the source tree, including former leaves.
    included = set()
    queue = [root_id]
    while queue:
        parent_id = queue.pop()
        if parent_id in included:
            continue
        included.add(parent_id)
        previous = old_pages.get(parent_id, {})
        if (parent_id not in orders and
                (not previous or previous.get("last_edited_time") != pages[parent_id].get("last_edited_time"))):
            orders[parent_id] = child_page_ids(page_blocks(parent_id))
        for child_id in orders.get(parent_id, []):
            if child_id in pages:
                continue
            child = api(f"pages/{child_id}")
            if trashed(child):
                # Preserve the parent reference for reconciliation below.
                pages[child_id] = child
                raise PageTrashed(child_id)
            if page_parent_id(child) != parent_id:
                raise RuntimeError("Notion page moved during traversal. Refusing an inconsistent sync.")
            pages[child_id] = child
            children_by_parent.setdefault(parent_id, []).append(child_id)
        queue.extend(children_by_parent.get(parent_id, []))

    # Discover the complete Notion subtree first. Only the published tree
    # promotes 일상, so moving it outside Study Record stops publication.
    if DAILY_ID in included:
        source_parent = page_parent_id(pages[DAILY_ID])
        if source_parent in children_by_parent:
            children_by_parent[source_parent].remove(DAILY_ID)

    ordered_children: dict[str, list[str]] = {}
    for parent_id, child_ids in children_by_parent.items():
        if parent_id not in included:
            continue
        parent = pages.get(parent_id)
        old_parent = old_pages.get(parent_id, {})
        cached = old_parent.get("children", [])
        same_members = set(cached) == set(child_ids)
        if (parent_id not in orders and parent and old_parent.get("children_order_checked")
                and old_parent.get("last_edited_time") == parent.get("last_edited_time")
                and same_members):
            ordered_children[parent_id] = cached
            continue

        # Notion's search endpoint has no ordering guarantee. The child blocks
        # on the parent page are returned in the order shown in Notion.
        block_order = orders[parent_id] if parent_id in orders else child_page_ids(page_blocks(parent_id))
        if any(i in old_pages and i not in pages for i in block_order):
            raise RuntimeError("A published child is still linked in Notion but unavailable. Refusing to delete its branch.")
        found = [page_id for page_id in block_order if page_id in child_ids]
        ordered_children[parent_id] = found + [page_id for page_id in child_ids if page_id not in found]

    index: dict[str, dict] = {}
    # A stable key order keeps the persisted state file unchanged when the
    # Notion inventory itself has not changed.
    for page_id in sorted(included):
        page = pages[page_id]
        parent_id = "" if page_id in BLOG_ROOTS else page_parent_id(page)
        index[page_id] = {
            "title": page_title(page),
            "icon": page_icon(page),
            "parent_id": parent_id,
            "children": ordered_children.get(page_id, []),
            "children_order_checked": True,
            "last_edited_time": page.get("last_edited_time", ""),
        }
    if DAILY_ID in index:
        index[DAILY_ID]["notion_order"] = -1  # Before Study Record (0) and coding-test (1).
    for item in index.values():
        for position, child_id in enumerate(item["children"]):
            if child_id in index:
                index[child_id]["notion_order"] = position
    for item in index.values():
        item.setdefault("notion_order", 0)
    for page_id, item in index.items():
        item["path"] = " / ".join([title for title, _ in page_ancestors(page_id, index)] + [item["title"]])
        ancestry_ids = [ancestor[1]["id"] for ancestor in page_ancestors(page_id, index)] + [page_id]
        item["notion_order_path"] = ".".join(f"{index[ancestor_id]['notion_order']:06d}" for ancestor_id in ancestry_ids)
    return index


def load_state() -> dict:
    if not STATE_FILE.exists():
        return {"pages": {}}
    return json.loads(STATE_FILE.read_text(encoding="utf-8"))


def save_state(index: dict[str, dict]) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps({"pages": index}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def page_ancestors(page_id: str, index: dict[str, dict]) -> list[tuple[str, dict]]:
    result = []
    parent_id = index[page_id]["parent_id"]
    while parent_id and parent_id in index:
        parent = index[parent_id]
        result.append((parent["title"], {"id": parent_id}))
        parent_id = parent["parent_id"]
    result.reverse()
    return result


def remove_post_for_page(page_id: str) -> None:
    for path in POSTS.glob("*-notion-*.md"):
        content = path.read_text(encoding="utf-8")
        match = re.search(r"^notion_id:\s*[\"']?([0-9a-f-]+)", content, flags=re.M)
        if match and match.group(1).replace("-", "") == page_id:
            path.unlink()


def remove_deleted_pages(old_pages: dict[str, dict], index: dict[str, dict]) -> None:
    missing = [page_id for page_id, item in old_pages.items() if item.get("imported") and page_id not in index]
    imported = [page_id for page_id, item in old_pages.items() if item.get("imported")]
    if len(old_pages) > 10 and len(index) < len(old_pages) // 2:
        raise RuntimeError(f"Notion page index shrank from {len(old_pages)} to {len(index)} pages; refusing deletion until integration access is checked.")
    if imported and len(missing) > max(5, len(imported) // 2):
        raise RuntimeError(f"Notion index lost {len(missing)} of {len(imported)} imported pages; refusing a mass deletion. Check integration access.")
    for page_id in missing:
        remove_post_for_page(page_id)
        remove_category_for_page(page_id)


def remove_category_for_page(page_id: str) -> None:
    """Remove a category by its stable Notion ID, even after slug expansion."""
    normalized_id = page_id.replace("-", "").lower()
    for category_file in CATEGORIES.glob("notion-*.md"):
        if notion_id_from_file(category_file) == normalized_id:
            category_file.unlink()


def is_category(page_id: str, index: dict[str, dict]) -> bool:
    item = index[page_id]
    return bool(item["children"]) or page_id in BLOG_ROOTS or item["parent_id"] == DAILY_ID


def refresh_published_order(index: dict[str, dict]) -> None:
    """Reconcile every published page's tree metadata without fetching bodies."""
    for category_file in CATEGORIES.glob("notion-*.md"):
        page_id = notion_id_from_file(category_file)
        if not page_id:
            continue
        item = index.get(page_id)
        if item and is_category(page_id, index):
            save_category(page_id, index)

    for post_path in POSTS.glob("*-notion-*.md"):
        content = post_path.read_text(encoding="utf-8")
        match = re.search(r"^notion_id:\s*[\"']?([0-9a-f-]+)", content, flags=re.M)
        if not match:
            continue
        page_id = match.group(1).replace("-", "")
        item = index.get(page_id)
        if not item:
            continue
        replacements = {
            "title": yaml_quote(item["title"]),
            "description": yaml_quote(blog_root_title(page_id, index) + "에서 가져온 기록입니다."),
            "notion_path": yaml_quote(item["path"]),
            "notion_order": str(item["notion_order"]),
            "notion_order_path": yaml_quote(item["notion_order_path"]),
            "notion_children": json.dumps(item["children"]),
        }
        categories, category_ids = page_categories(page_id, index)
        replacements["categories"] = categories
        replacements["notion_category_ids"] = category_ids
        for key, value in replacements.items():
            pattern = rf"^{key}:.*$"
            line = f"{key}: {value}"
            if re.search(pattern, content, flags=re.M):
                content = re.sub(pattern, lambda _: line, content, count=1, flags=re.M)
            else:
                content = re.sub(r"\n---\s*\n", f"\n{line}\n---\n", content, count=1)
        post_path.write_text(content, encoding="utf-8")


def page_categories(page_id: str, index: dict[str, dict]) -> tuple[str, str]:
    """Return Jekyll's stable URL category and the full Notion category path."""
    ancestor_ids = [item[1]["id"] for item in page_ancestors(page_id, index)]
    category_ids = [ancestor_id for ancestor_id in ancestor_ids if is_category(ancestor_id, index)]
    direct_category_id = (category_ids[1] if len(category_ids) > 1
                          else category_ids[0] if category_ids else page_id)
    if is_category(page_id, index) and page_id not in BLOG_ROOTS:
        category_ids.append(page_id)
    direct_category = index[direct_category_id]["title"]
    categories = "[" + yaml_quote(direct_category) + "]"
    category_id_values = "[" + ", ".join(yaml_quote(value) for value in category_ids) + "]"
    return categories, category_id_values


def cleanup_orphan_media() -> None:
    if not MEDIA.exists():
        return
    referenced = set()
    for post in POSTS.glob("*-notion-*.md"):
        referenced.update(re.findall(r"\]\((/assets/images/notion/[^)]+)\)", post.read_text(encoding="utf-8")))
    for path in MEDIA.iterdir():
        if path.is_file() and f"/assets/images/notion/{path.name}" not in referenced:
            path.unlink()


def children(block_id: str) -> list[dict]:
    result: list[dict] = []
    cursor = None
    while True:
        params = {"page_size": 100}
        if cursor:
            params["start_cursor"] = cursor
        data = api(f"blocks/{block_id}/children", params)
        result.extend(data["results"])
        if not data.get("has_more"):
            return result
        cursor = data["next_cursor"]


def redact_secrets(value: str) -> str:
    """Mask credentials before imported text reaches public posts."""
    value = re.sub(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", "[REDACTED PRIVATE KEY]", value, flags=re.S)
    value = re.sub(r"\b(?:AKIA|ASIA|AIDA|AROA|ANPA|ANVA|AGPA)[A-Z0-9]{16}\b", "[REDACTED AWS ACCESS KEY]", value)
    value = re.sub(r'''(?im)(aws[_ -]?secret[_ -]?access[_ -]?key|secret[_ -]?access[_ -]?key|client[_ -]?secret|access[_ -]?token|api[_ -]?key|password|passwd|token)(\s*[:=]\s*)(?:"[^"]*"|'[^']*'|[^\s,;]+)''', r"\1\2[REDACTED]", value)
    value = re.sub(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b", "[REDACTED GITHUB TOKEN]", value)
    return value


def rich_text(items: list[dict], format_annotations: bool = True) -> str:
    """Render Notion rich text without ambiguous Markdown delimiter runs."""
    parts = []
    for item in items or []:
        value = redact_secrets(item.get("plain_text", ""))
        if not format_annotations:
            parts.append(value)
            continue

        value = html_escape(value)
        ann = item.get("annotations", {})
        if ann.get("code"):
            value = f"<code>{value}</code>"
        if ann.get("bold"):
            value = f"<strong>{value}</strong>"
        if ann.get("italic"):
            value = f"<em>{value}</em>"
        if ann.get("strikethrough"):
            value = f"<del>{value}</del>"
        href = (item.get("href") or (item.get("text", {}).get("link") or {}).get("url"))
        if href:
            value = f'<a href="{html_escape(href, quote=True)}">{value}</a>'
        parts.append(value)
    return "".join(parts)


def download_notion_file(block: dict, file_obj: dict, reuse_existing: bool = False) -> str:
    url = file_obj.get("url")
    if not url:
        return ""
    block_id = block["id"].replace("-", "")
    if reuse_existing:
        cached = sorted(MEDIA.glob(f"{block_id}.*"))
        if cached:
            written_media.add(cached[0])
            return f"/assets/images/notion/{cached[0].name}"
    ext = Path(urlparse(url).path).suffix.lower()
    response = None

    for attempt in range(6):
        try:
            response = requests.get(url, timeout=(20, 90))
            if response.status_code in (401, 403, 404):
                # Notion-hosted file URLs are temporary. Refresh the URL from the block.
                if attempt == 5:
                    response.raise_for_status()
                latest = api(f"blocks/{block['id']}")
                latest_data = latest.get(latest.get("type", ""), {})
                refreshed = latest_data.get("file") or latest_data.get("external") or {}
                url = refreshed.get("url", url)
                ext = Path(urlparse(url).path).suffix.lower() or ext
                continue
            if response.status_code == 429 or response.status_code >= 500:
                if attempt == 5:
                    response.raise_for_status()
                delay = int(response.headers.get("Retry-After", str(min(2 ** attempt, 30))))
                print(f"Temporary file download response {response.status_code}; retrying in {delay}s.", flush=True)
                time.sleep(delay)
                continue
            response.raise_for_status()
            break
        except (requests.ConnectionError, requests.Timeout) as exc:
            if attempt == 5:
                raise
            delay = min(2 ** attempt, 30)
            print(f"File download interrupted ({type(exc).__name__}); retrying in {delay}s.", flush=True)
            time.sleep(delay)

    content_type = response.headers.get("Content-Type", "").split(";", 1)[0]
    if not ext:
        ext = mimetypes.guess_extension(file_obj.get("mime_type") or content_type) or ".bin"
    MEDIA.mkdir(parents=True, exist_ok=True)
    target = MEDIA / f"{block_id}{ext}"
    if not target.exists() or target.read_bytes() != response.content:
        target.write_bytes(response.content)
    written_media.add(target)
    return f"/assets/images/notion/{target.name}"

def page_title(block: dict) -> str:
    kind = block.get("type")
    data = block.get(kind, {})
    if kind == "child_page":
        return strip_title_markdown(redact_secrets(data.get("title", "제목 없음")))
    props = block.get("properties", {})
    for prop in props.values():
        if isinstance(prop, dict) and prop.get("type") == "title":
            # Keep Notion emphasis as plain title text. Markdown syntax is not
            # interpreted in Jekyll front matter, so emitting rich_text() here
            # would expose literal ** and * characters in page headings.
            value = "".join(redact_secrets(item.get("plain_text", ""))
                            for item in prop.get("title", []))
            return strip_title_markdown(value) or "제목 없음"
    return "제목 없음"


def strip_title_markdown(value: str) -> str:
    """Remove inline Markdown delimiters from titles stored as plain text."""
    value = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", value)
    value = re.sub(r"\*{1,3}|~{2}|`+", "", value)
    return value


def page_icon(page: dict) -> str:
    icon = page.get("icon") or {}
    return icon.get("emoji", "") if icon.get("type") == "emoji" else ""


def render_blocks(blocks: list[dict], depth: int = 0,
                  index: dict[str, dict] | None = None,
                  reuse_existing_media: bool = False) -> str:
    out: list[tuple[str, bool]] = []
    for block in blocks:
        kind = block.get("type")
        data = block.get(kind, {})
        text = rich_text(data.get("rich_text", []))
        is_list = kind in ("bulleted_list_item", "numbered_list_item", "to_do")
        if kind == "paragraph":
            rendered = text
        elif kind in ("heading_1", "heading_2", "heading_3"):
            rendered = f"{'#' * int(kind[-1])} {text}"
        elif kind == "bulleted_list_item":
            rendered = f"{'  ' * depth}- {text}"
        elif kind == "numbered_list_item":
            rendered = f"{'  ' * depth}1. {text}"
        elif kind == "to_do":
            rendered = f"{'  ' * depth}- [{'x' if data.get('checked') else ' '}] {text}"
        elif kind == "code":
            language = re.sub(r"\s+", "-", data.get("language", "").strip().lower())
            # Notion's "plain text" is not a valid single-token Markdown info
            # string. Keep plain blocks unlabelled so Kramdown parses their fences.
            if language in {"plain-text", "plaintext", "text"}:
                language = ""
            elif not re.fullmatch(r"[a-z0-9_+.-]+", language):
                language = ""
            body = rich_text(data.get("rich_text", []), format_annotations=False)
            fence = "`" * max(3, max((len(match.group(0)) for match in re.finditer(r"`+", body)), default=0) + 1)
            rendered = f"{fence}{language}\n{body}\n{fence}"
        elif kind == "quote":
            rendered = "\n".join(f"> {line}" for line in text.splitlines())
        elif kind == "callout":
            icon = data.get("icon", {}).get("emoji", "💡")
            rendered = f"> {icon} {text}"
        elif kind == "divider":
            rendered = "---"
        elif kind in ("image", "file", "pdf"):
            file_obj = data.get("file") or data.get("external") or {}
            source = download_notion_file(block, file_obj, reuse_existing_media) if data.get("file") else file_obj.get("url", "")
            caption = rich_text(data.get("caption", [])) or "Notion 첨부 파일"
            if source:
                rendered = f"![{caption}]({source})" if kind == "image" else f"[{caption}]({source})"
            else:
                rendered = ""
        elif kind in ("bookmark", "link_preview", "embed", "video", "audio"):
            source = data.get("url") or data.get("external", {}).get("url", "")
            rendered = f"[{source}]({source})" if source else ""
        elif kind == "table":
            rows = children(block["id"])
            table_rows = []
            for row in rows:
                cells = row.get("table_row", {}).get("cells", [])
                table_rows.append([rich_text(cell) for cell in cells])
            if table_rows:
                width = max(map(len, table_rows))
                fmt = lambda row: "| " + " | ".join(escape_table_cell(cell) for cell in (row + [""] * width)[:width]) + " |"
                rows = [fmt(table_rows[0]), fmt(["---"] * width)]
                rows.extend(fmt(row) for row in table_rows[1:])
                rendered = "\n".join(rows)
            else:
                rendered = ""
        elif kind == "child_database":
            rendered = f"> Notion 데이터베이스: {data.get('title', '열기')} (데이터베이스 내용은 별도 내보내기가 필요합니다.)"
        elif kind == "child_page":
            # Keep the page block in place; Jekyll resolves the marker to the
            # corresponding category or post URL when it renders the page.
            child_id = block.get("id", "").replace("-", "").lower()
            if child_id == DAILY_ID:
                continue
            if child_id and (index is None or child_id in index):
                rendered = f'<span data-notion-child-page="{child_id}"></span>'
            else:
                rendered = strip_title_markdown(data.get("title", "제목 없음"))
        elif kind == "synced_block":
            rendered = render_blocks(children(block["id"]), depth + 1, index,
                                     reuse_existing_media) if block.get("has_children") else ""
        elif text:
            rendered = text
        else:
            rendered = ""

        # A child_page block is a link in the parent page, not an instruction
        # to inline the child page's body. Its contents are rendered on its
        # own page and pulled separately when that page itself is refreshed.
        if block.get("has_children") and kind not in ("table", "synced_block", "child_page"):
            nested = render_blocks(children(block["id"]), depth + 1, index,
                                   reuse_existing_media)
            if nested:
                rendered = f"{rendered}\n{nested}" if is_list and rendered else "\n\n".join(part for part in (rendered, nested) if part)
        if rendered:
            out.append((rendered, is_list))
    parts: list[str] = []
    previous_was_list = False
    for rendered, is_list in out:
        parts.append(("\n" if previous_was_list and is_list else "\n\n") + rendered if parts else rendered)
        previous_was_list = is_list
    return "".join(parts).strip()


def escape_table_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\r\n", "<br>").replace("\n", "<br>").replace("\r", "<br>")


def yaml_quote(value: str) -> str:
    return json.dumps(redact_secrets(value), ensure_ascii=False)


def slug_id(page_id: str) -> str:
    page_id = page_id.replace("-", "").lower()
    prefix = page_id[:16]
    if page_id in FULL_SLUG_IDS or (prefix in COLLIDING_SLUG_IDS and page_id != SHORT_SLUG_KEEPERS.get(prefix)):
        return page_id
    return prefix


def notion_id_from_file(path: Path) -> str | None:
    content = path.read_text(encoding="utf-8")
    match = re.search(r"^notion_id:\s*[\"']?([0-9a-f-]+)", content, flags=re.M)
    return match.group(1).replace("-", "").lower() if match else None


def configure_slug_ids(index: dict[str, dict]) -> None:
    """Keep existing short URLs where possible and expand every colliding ID."""
    global COLLIDING_SLUG_IDS, SHORT_SLUG_KEEPERS
    groups: dict[str, set[str]] = {}
    for page_id in index:
        groups.setdefault(page_id[:16], set()).add(page_id)
    FULL_SLUG_IDS.clear()
    keepers: dict[str, str] = {}
    candidates = [*sorted(POSTS.glob("*-notion-*.md")), *sorted(CATEGORIES.glob("notion-*.md"))]
    for path in candidates:
        page_id = notion_id_from_file(path)
        if not page_id:
            continue
        prefix = page_id[:16]
        # Reserve published filenames even when a sibling disappears from
        # search. A full-length URL must never shrink onto another page.
        if path.stem.endswith(f"notion-{page_id}"):
            FULL_SLUG_IDS.add(page_id)
        elif path.stem.endswith(f"notion-{prefix}"):
            groups.setdefault(prefix, set()).add(page_id)
            keepers.setdefault(prefix, page_id)
    COLLIDING_SLUG_IDS = {prefix: ids for prefix, ids in groups.items() if len(ids) > 1}
    for prefix, ids in COLLIDING_SLUG_IDS.items():
        keepers.setdefault(prefix, sorted(ids)[0])
    SHORT_SLUG_KEEPERS = keepers


def normalize_existing_slug_paths(index: dict[str, dict]) -> int:
    """Move collision-affected files to unique IDs without changing safe URLs."""
    changed = 0
    for path in sorted(POSTS.glob("*-notion-*.md")):
        page_id = notion_id_from_file(path)
        if not page_id or page_id not in index or not re.match(r"^\d{4}-\d{2}-\d{2}-notion-", path.name):
            continue
        target = POSTS / f"{path.name[:10]}-notion-{slug_id(page_id)}.md"
        if path == target:
            continue
        if target.exists() and notion_id_from_file(target) == page_id:
            path.unlink()
        elif not target.exists():
            path.rename(target)
        else:
            raise RuntimeError(f"Post slug collision while moving {path} to {target}.")
        changed += 1

    for path in sorted(CATEGORIES.glob("notion-*.md")):
        page_id = notion_id_from_file(path)
        if not page_id or page_id not in index:
            continue
        target = CATEGORIES / f"notion-{slug_id(page_id)}.md"
        if path == target:
            continue
        if target.exists() and notion_id_from_file(target) == page_id:
            path.unlink()
        elif not target.exists():
            path.rename(target)
        else:
            raise RuntimeError(f"Category slug collision while moving {path} to {target}.")
        changed += 1
    return changed


def safe_date(value: str) -> tuple[str, str]:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed.strftime("%Y-%m-%d"), parsed.strftime("%Y-%m-%d %H:%M:%S %z")


def blog_root_title(page_id: str, index: dict[str, dict]) -> str:
    ancestors = page_ancestors(page_id, index)
    return ancestors[0][0] if ancestors else index[page_id]["title"]


def save_category(page_id: str, index: dict[str, dict]) -> None:
    item = index[page_id]
    title, parent_id, icon = item["title"], item["parent_id"], item.get("icon", "")
    root_title = blog_root_title(page_id, index)
    key = slug_id(page_id)
    path = CATEGORIES / f"notion-{key}.md"
    lines = ["---", "layout: category", f"title: {yaml_quote(title)}", f"slug: notion-{key}",
             f"description: {yaml_quote(root_title + '에서 가져온 Notion 분류입니다.')}",
             f"notion_id: {page_id}", f"notion_order: {item['notion_order']}",
             f"notion_children: {json.dumps(item['children'])}"]
    if icon:
        lines.append(f"notion_icon: {yaml_quote(icon)}")
    if parent_id:
        lines.append(f"parent_notion_id: {yaml_quote(parent_id.replace('-', ''))}")
    lines += ["---", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


seen: set[str] = set()
written: set[Path] = set()
written_media: set[Path] = set()
written_categories: set[Path] = set()
COLLIDING_SLUG_IDS: dict[str, set[str]] = {}
SHORT_SLUG_KEEPERS: dict[str, str] = {}
FULL_SLUG_IDS: set[str] = set()


def walk(page_id: str, title: str, parents: list[tuple[str, dict]], index: dict[str, dict],
         recurse: bool = True, old_pages: dict[str, dict] | None = None,
         prepared: dict | None = None) -> None:
    page_id = page_id.replace("-", "")
    if page_id in seen:
        return
    seen.add(page_id)
    if len(seen) % 25 == 0:
        print(f"Visited {len(seen)} Notion pages so far.", flush=True)
    if prepared and page_id in prepared:
        page, blocks = prepared.pop(page_id)
    else:
        page = api(f"pages/{page_id}")
        blocks = page_blocks(page_id)
    title = page_title(page) or title
    subpages = [b for b in blocks if b.get("type") == "child_page"]
    if is_category(page_id, index):
        save_category(page_id, index)
        written_categories.add(CATEGORIES / f"notion-{slug_id(page_id)}.md")

    previous = (old_pages or {}).get(page_id, {})
    unchanged_since_sync = bool(previous.get("last_edited_time")) and (
        previous.get("last_edited_time") == index[page_id].get("last_edited_time"))
    body = redact_secrets(render_blocks(
        blocks, index=index, reuse_existing_media=unchanged_since_sync))
    body, preview_count = link_previews.replace_standalone_links(body, LINK_PREVIEW_CACHE)
    if preview_count:
        print(f"Rendered {preview_count} link preview card(s) for {title}.", flush=True)
    # Category pages that contain useful notes are also preserved as posts.
    if body or not subpages or page_id in BLOG_ROOTS:
        created = page.get("created_time", "2026-01-01T00:00:00Z")
        day, date = safe_date(created)
        post_path = POSTS / f"{day}-notion-{slug_id(page_id)}.md"
        breadcrumb = " / ".join([item[0] for item in parents] + [title])
        categories_yaml, category_ids_yaml = page_categories(page_id, index)
        root_title = blog_root_title(page_id, index)
        front = ["---", "layout: post", f"title: {yaml_quote(title)}", f"date: {date}",
                 f"categories: {categories_yaml}", "tags: [Notion 가져오기]",
                 f"description: {yaml_quote(root_title + '에서 가져온 기록입니다.')}",
                 f"notion_id: {page_id}", f"notion_path: {yaml_quote(breadcrumb)}",
                 f"notion_category_ids: {category_ids_yaml}",
                 f"notion_order: {index[page_id]['notion_order']}",
                 f"notion_order_path: {yaml_quote(index[page_id]['notion_order_path'])}",
                 f"notion_children: {json.dumps(index[page_id]['children'])}"]
        if index[page_id].get("icon"):
            front.append(f"notion_icon: {yaml_quote(index[page_id]['icon'])}")
        front += ["---", "", "{% raw %}"]
        # Notion content is user-authored Markdown, so Liquid-like examples
        # (for example GitHub Actions `${{ secrets.NAME }}` or Java array braces)
        # must remain literal instead of being parsed as Jekyll template syntax.
        post_path.write_text("\n".join(front) + body + "\n{% endraw %}\n", encoding="utf-8")
        written.add(post_path)
    elif subpages:
        remove_post_for_page(page_id)

    if recurse:
        for child_id in index[page_id]["children"]:
            walk(child_id, index[child_id]["title"], page_ancestors(child_id, index),
                 index, old_pages=old_pages, prepared=prepared)


def normalize_existing_code_fences() -> int:
    """Repair legacy Notion fences whose multiword language broke Markdown parsing."""
    changed = 0
    for post_path in POSTS.glob("*-notion-*.md"):
        content = post_path.read_text(encoding="utf-8")
        repaired = content.replace("```plain text", "```")
        if repaired != content:
            post_path.write_text(repaired, encoding="utf-8")
            changed += 1
    return changed


def normalize_existing_titles() -> int:
    """Remove Markdown title delimiters from previously imported front matter."""
    changed = 0
    for path in [*POSTS.glob("*-notion-*.md"), *CATEGORIES.glob("notion-*.md")]:
        content = path.read_text(encoding="utf-8")
        updated_lines = []
        file_changed = False
        for line in content.splitlines():
            match = re.match(r"^(title:\s*)(.+?)\s*$", line)
            if not match:
                updated_lines.append(line)
                continue
            raw_value = match.group(2)
            try:
                title = json.loads(raw_value)
            except json.JSONDecodeError:
                updated_lines.append(line)
                continue
            normalized = strip_title_markdown(title)
            replacement = match.group(1) + yaml_quote(normalized)
            updated_lines.append(replacement)
            file_changed |= replacement != line
        if file_changed:
            path.write_text("\n".join(updated_lines) + "\n", encoding="utf-8")
            changed += 1
    return changed


def main() -> None:
    POSTS.mkdir(exist_ok=True)
    CATEGORIES.mkdir(exist_ok=True)
    repaired_posts = normalize_existing_code_fences()
    if repaired_posts:
        print(f"Repaired plain-text code fences in {repaired_posts} imported posts.", flush=True)
    normalized_titles = normalize_existing_titles()
    if normalized_titles:
        print(f"Removed Markdown delimiters from titles in {normalized_titles} imported files.", flush=True)
    old_state = load_state()
    old_pages = old_state.get("pages", {})
    index, prepared = build_page_index(old_pages)
    configure_slug_ids(index)
    renamed_files = normalize_existing_slug_paths(index)
    if renamed_files:
        print(f"Moved {renamed_files} files to collision-safe Notion IDs.", flush=True)
    if REPAIR_COLLISIONS:
        collision_pages = sorted(
            (page_id for ids in COLLIDING_SLUG_IDS.values() for page_id in ids if page_id in index),
            key=lambda page_id: (index[page_id].get("notion_order_path", ""), page_id),
        )
        selected_batch = collision_pages[COLLISION_OFFSET:COLLISION_OFFSET + COLLISION_BATCH_SIZE]
        SELECTED_PAGE_IDS[:] = selected_batch
        EXACT_PAGE_IDS.clear()
        EXACT_PAGE_IDS.update(selected_batch)
        print(f"Repairing slug collisions {COLLISION_OFFSET + 1}-{COLLISION_OFFSET + len(selected_batch)} of {len(collision_pages)} pages.", flush=True)
    remove_deleted_pages(old_pages, index)
    refresh_published_order(index)

    # Every manual or scheduled run updates the parent-child index. A first
    # manual run establishes a baseline without importing the whole workspace.
    missing_selected = [page_id for page_id in SELECTED_PAGE_IDS if page_id not in index]
    if missing_selected:
        raise RuntimeError(f"Selected Notion pages are outside the Study Record tree or unavailable: {', '.join(missing_selected)}")
    if not old_pages and not SELECTED_PAGE_IDS:
        # A scheduled run before the first manual import records a safe baseline
        # without publishing the entire existing Study Record tree.
        save_state(index)
        print(f"Saved initial Notion index for {len(index)} pages; existing pages remain staged for manual import.", flush=True)
        return

    # A Notion page is a post of its own. Its child_page blocks define tree
    # structure, but their content is not embedded in the parent's post body.
    # Therefore a body edit only needs that page; new explicitly selected
    # subtrees are the only cases that recurse through descendants.
    candidates: dict[str, bool] = {}
    for selected_id in SELECTED_PAGE_IDS:
        candidates[selected_id] = selected_id not in EXACT_PAGE_IDS
    if candidates.get(ROOT_ID.replace("-", "")) and DAILY_ID in index:
        candidates.setdefault(DAILY_ID, True)
    if old_pages:
        for page_id, item in index.items():
            previous = old_pages.get(page_id)
            if previous is None:
                # Added pages are each selected directly. This also handles a
                # new subtree without refetching already-published siblings.
                candidates.setdefault(page_id, False)
            elif page_changed(previous, item):
                candidates.setdefault(page_id, False)

    if FORCE_FULL_REFRESH:
        for page_id, previous in old_pages.items():
            if page_id in index and previous.get("imported"):
                candidates[page_id] = False
        print(f"Full refresh requested; rebuilding {len(candidates)} Notion page(s).", flush=True)

    # Suppress descendants only when an explicitly selected recursive root
    # already covers them. Automatic changes are synchronized page by page.
    roots = {
        page_id: recurse for page_id, recurse in candidates.items()
        if not any(candidates.get(ancestor[1]["id"], False)
                   for ancestor in page_ancestors(page_id, index))
    }
    print(f"Notion index: {len(index)} pages; refreshing {len(roots)} page groups.", flush=True)
    for page_id, recurse in roots.items():
        ancestors = page_ancestors(page_id, index)
        for _, ancestor in ancestors:
            ancestor_id = ancestor["id"]
            if is_category(ancestor_id, index):
                save_category(ancestor_id, index)
                written_categories.add(CATEGORIES / f"notion-{slug_id(ancestor_id)}.md")
        walk(page_id, index[page_id]["title"], ancestors, index,
             recurse=recurse, old_pages=old_pages, prepared=prepared)

    # Save the complete inventory, preserving the staged-import flag.
    for page_id, item in index.items():
        item["imported"] = bool(old_pages.get(page_id, {}).get("imported")) or any(
            page_id == root or (recurse and root in {a[1]["id"] for a in page_ancestors(page_id, index)})
            for root, recurse in roots.items()
        )
    for category_file in CATEGORIES.glob("notion-*.md"):
        category_id = notion_id_from_file(category_file)
        if category_id in index and not is_category(category_id, index):
            category_file.unlink()
    save_state(index)
    link_previews.save_cache(LINK_PREVIEW_CACHE)
    cleanup_orphan_media()
    print(f"Synced {len(roots)} changed page groups: {len(written)} posts, {len(written_categories)} categories, and {len(written_media)} media files.", flush=True)



if __name__ == "__main__":
    main()
