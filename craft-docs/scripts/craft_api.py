#!/usr/bin/env python3
"""Zero-dependency CLI wrapper for Craft Connect API v1.

Environment variables:
  CRAFT_API_BASE  Base URL, e.g. https://connect.craft.do/links/<LINK_ID>/api/v1
  CRAFT_API_KEY   Optional Bearer token (if the link requires auth)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

def get_base_url() -> str:
    base = os.environ.get("CRAFT_API_BASE", "").strip()
    if not base:
        sys.stderr.write(
            "Error: set CRAFT_API_BASE to your Craft Connect API v1 URL "
            "(e.g. https://connect.craft.do/links/<LINK_ID>/api/v1).\n"
        )
        sys.exit(2)
    return base.rstrip("/")


def request(
    method: str,
    path: str,
    params: dict[str, Any] | None = None,
    body: Any = None,
    accept: str = "application/json",
    timeout: int = 30,
) -> Any:
    url = f"{get_base_url()}{path}"
    if params:
        cleaned: list[tuple[str, str]] = []
        for k, v in params.items():
            if v is None:
                continue
            if isinstance(v, bool):
                cleaned.append((k, "true" if v else "false"))
            elif isinstance(v, list):
                for item in v:
                    cleaned.append((k, str(item)))
            else:
                cleaned.append((k, str(v)))
        if cleaned:
            url += "?" + urllib.parse.urlencode(cleaned)

    headers = {
        "Accept": accept,
        "User-Agent": "craft-docs-cli/1.0",
    }
    api_key = os.environ.get("CRAFT_API_KEY")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    data = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")

    req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            if accept == "text/markdown":
                return raw
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        sys.stderr.write(f"HTTP {exc.code} {exc.reason}: {err_body}\n")
        sys.exit(1)
    except urllib.error.URLError as exc:
        sys.stderr.write(f"Network error: {exc.reason}\n")
        sys.exit(1)


def read_markdown_arg(markdown: str | None, file_path: str | None) -> str:
    if file_path:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    if markdown is not None:
        return markdown
    if not sys.stdin.isatty():
        return sys.stdin.read()
    sys.stderr.write("Error: provide --markdown, --file, or pipe content via stdin.\n")
    sys.exit(2)


def output(data: Any) -> None:
    if isinstance(data, str):
        print(data)
    else:
        print(json.dumps(data, indent=2, ensure_ascii=False))


def build_destination(folder_id: str | None, destination: str | None) -> dict[str, str]:
    if folder_id and destination:
        sys.stderr.write("Error: use either --folder-id or --destination, not both.\n")
        sys.exit(2)
    if folder_id:
        return {"folderId": folder_id}
    return {"destination": destination or "unsorted"}


def cmd_info(_: argparse.Namespace) -> None:
    output(request("GET", "/connection"))


def cmd_folders(_: argparse.Namespace) -> None:
    output(request("GET", "/folders"))


def cmd_folder_create(args: argparse.Namespace) -> None:
    folder: dict[str, str] = {"name": args.name}
    if args.parent:
        folder["parentFolderId"] = args.parent
    output(request("POST", "/folders", body={"folders": [folder]}))


def cmd_docs(args: argparse.Namespace) -> None:
    if args.folder_id and args.location:
        sys.stderr.write("Error: use either --folder-id or --location, not both.\n")
        sys.exit(2)
    if not args.folder_id and not args.location:
        sys.stderr.write(
            "Error: specify --folder-id or --location (unsorted/daily_notes/templates/trash) "
            "to avoid timing out on large spaces.\n"
        )
        sys.exit(2)
    params: dict[str, Any] = {
        "folderId": args.folder_id,
        "location": args.location,
        "fetchMetadata": args.metadata if args.metadata else None,
        "createdDateGte": args.created_gte,
        "createdDateLte": args.created_lte,
        "lastModifiedDateGte": args.modified_gte,
        "lastModifiedDateLte": args.modified_lte,
        "dailyNoteDateGte": args.daily_gte,
        "dailyNoteDateLte": args.daily_lte,
    }
    output(request("GET", "/documents", params=params))


def cmd_doc_create(args: argparse.Namespace) -> None:
    body: dict[str, Any] = {
        "documents": [{"title": args.title}],
        "destination": build_destination(args.folder_id, args.destination),
    }
    res = request("POST", "/documents", body=body)
    if args.markdown is not None or args.file:
        items = res.get("items") or []
        if not items or "id" not in items[0]:
            output(res)
            sys.stderr.write("Warning: document created, but could not determine its id to insert markdown.\n")
            return
        doc_id = items[0]["id"]
        md = read_markdown_arg(args.markdown, args.file)
        insert_res = request(
            "POST",
            "/blocks",
            body={
                "markdown": md,
                "position": {"pageId": doc_id, "position": "end"},
            },
        )
        output({"document": items[0], "blocks": insert_res})
        return
    output(res)


def cmd_doc_move(args: argparse.Namespace) -> None:
    ids = [i.strip() for i in args.ids.split(",") if i.strip()]
    body = {
        "documentIds": ids,
        "destination": build_destination(args.folder_id, args.destination),
    }
    output(request("PUT", "/documents/move", body=body))


def cmd_doc_delete(args: argparse.Namespace) -> None:
    ids = [i.strip() for i in args.ids.split(",") if i.strip()]
    output(request("DELETE", "/documents", body={"documentIds": ids}))


def cmd_search(args: argparse.Namespace) -> None:
    params: dict[str, Any] = {
        "include": args.query,
        "regexps": args.regex,
        "location": args.location,
        "folderIds": [x.strip() for x in args.folder_ids.split(",")] if args.folder_ids else None,
        "documentIds": [x.strip() for x in args.document_ids.split(",")] if args.document_ids else None,
        "fetchBlocks": True if args.blocks else None,
    }
    output(request("GET", "/documents/search", params=params))


def cmd_read(args: argparse.Namespace) -> None:
    if bool(args.id) == bool(args.date):
        sys.stderr.write("Error: specify exactly one of --id or --date.\n")
        sys.exit(2)
    params: dict[str, Any] = {
        "id": args.id,
        "date": args.date,
        "maxDepth": args.depth,
        "fetchMetadata": True if args.metadata else None,
    }
    accept = "text/markdown" if args.markdown else "application/json"
    output(request("GET", "/blocks", params=params, accept=accept))


def cmd_block_search(args: argparse.Namespace) -> None:
    params: dict[str, Any] = {
        "blockId": args.block_id,
        "pattern": args.pattern,
        "caseSensitive": True if args.case_sensitive else None,
        "beforeBlockCount": args.before,
        "afterBlockCount": args.after,
        "fetchBlocks": True if args.blocks else None,
    }
    output(request("GET", "/blocks/search", params=params))


def cmd_append(args: argparse.Namespace) -> None:
    md = read_markdown_arg(args.markdown, args.file)
    if args.sibling_id:
        position: dict[str, str] = {"siblingId": args.sibling_id, "position": args.rel}
    elif args.date:
        position = {"date": args.date, "position": args.position}
    elif args.page_id:
        position = {"pageId": args.page_id, "position": args.position}
    else:
        sys.stderr.write("Error: specify --page-id, --date, or --sibling-id.\n")
        sys.exit(2)
    output(request("POST", "/blocks", body={"markdown": md, "position": position}))


def cmd_update_block(args: argparse.Namespace) -> None:
    md = read_markdown_arg(args.markdown, args.file)
    output(request("PUT", "/blocks", body={"blocks": [{"id": args.id, "markdown": md}]}))


def cmd_delete_blocks(args: argparse.Namespace) -> None:
    ids = [i.strip() for i in args.ids.split(",") if i.strip()]
    output(request("DELETE", "/blocks", body={"blockIds": ids}))


def cmd_tasks(args: argparse.Namespace) -> None:
    params: dict[str, Any] = {
        "scope": args.scope,
        "documentId": args.document_id,
    }
    output(request("GET", "/tasks", params=params))


def cmd_collections(args: argparse.Namespace) -> None:
    params: dict[str, Any] = {
        "documentIds": [x.strip() for x in args.document_ids.split(",")] if args.document_ids else None,
    }
    output(request("GET", "/collections", params=params))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Craft Connect API v1 CLI helper")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("info", help="Get connected Craft space info")
    sp.set_defaults(func=cmd_info)

    sp = sub.add_parser("folders", help="List all folders")
    sp.set_defaults(func=cmd_folders)

    sp = sub.add_parser("folder-create", help="Create a folder")
    sp.add_argument("--name", required=True)
    sp.add_argument("--parent", help="Parent folder ID")
    sp.set_defaults(func=cmd_folder_create)

    sp = sub.add_parser("docs", help="List documents in a folder or virtual location")
    sp.add_argument("--folder-id")
    sp.add_argument("--location", choices=["unsorted", "daily_notes", "templates", "trash"])
    sp.add_argument("--metadata", action="store_true")
    sp.add_argument("--created-gte")
    sp.add_argument("--created-lte")
    sp.add_argument("--modified-gte")
    sp.add_argument("--modified-lte")
    sp.add_argument("--daily-gte")
    sp.add_argument("--daily-lte")
    sp.set_defaults(func=cmd_docs)

    sp = sub.add_parser("doc-create", help="Create a document (optionally with initial markdown)")
    sp.add_argument("--title", required=True)
    sp.add_argument("--folder-id")
    sp.add_argument("--destination", choices=["unsorted", "templates"])
    sp.add_argument("--markdown")
    sp.add_argument("--file")
    sp.set_defaults(func=cmd_doc_create)

    sp = sub.add_parser("doc-move", help="Move documents to a folder or virtual location")
    sp.add_argument("--ids", required=True, help="Comma-separated document IDs")
    sp.add_argument("--folder-id")
    sp.add_argument("--destination", choices=["unsorted", "templates"])
    sp.set_defaults(func=cmd_doc_move)

    sp = sub.add_parser("doc-delete", help="Delete documents (moves to trash)")
    sp.add_argument("--ids", required=True, help="Comma-separated document IDs")
    sp.set_defaults(func=cmd_doc_delete)

    sp = sub.add_parser("search", help="Search across documents")
    sp.add_argument("--query", action="append", help="Search term (repeatable)")
    sp.add_argument("--regex", action="append", help="RE2 regex pattern (repeatable)")
    sp.add_argument("--folder-ids", help="Comma-separated folder IDs")
    sp.add_argument("--document-ids", help="Comma-separated document IDs")
    sp.add_argument("--location", choices=["unsorted", "daily_notes", "templates", "trash"])
    sp.add_argument("--blocks", action="store_true", help="Include matched blocks")
    sp.set_defaults(func=cmd_search)

    sp = sub.add_parser("read", help="Read a document/block tree or daily note")
    sp.add_argument("--id", help="Document or block ID")
    sp.add_argument("--date", help="Daily note date: YYYY-MM-DD, today, yesterday, tomorrow")
    sp.add_argument("--depth", type=int, default=-1, help="maxDepth (-1 = full tree)")
    sp.add_argument("--markdown", action="store_true", help="Request text/markdown")
    sp.add_argument("--metadata", action="store_true")
    sp.set_defaults(func=cmd_read)

    sp = sub.add_parser("block-search", help="Search within a single document/block")
    sp.add_argument("--block-id", required=True)
    sp.add_argument("--pattern", required=True)
    sp.add_argument("--case-sensitive", action="store_true")
    sp.add_argument("--before", type=int)
    sp.add_argument("--after", type=int)
    sp.add_argument("--blocks", action="store_true")
    sp.set_defaults(func=cmd_block_search)

    sp = sub.add_parser("append", help="Insert markdown blocks into a page or daily note")
    sp.add_argument("--page-id")
    sp.add_argument("--date", help="Daily note date: YYYY-MM-DD, today, yesterday, tomorrow")
    sp.add_argument("--sibling-id")
    sp.add_argument("--position", choices=["start", "end"], default="end")
    sp.add_argument("--rel", choices=["before", "after"], default="after")
    sp.add_argument("--markdown")
    sp.add_argument("--file")
    sp.set_defaults(func=cmd_append)

    sp = sub.add_parser("update-block", help="Update a block's markdown content")
    sp.add_argument("--id", required=True)
    sp.add_argument("--markdown")
    sp.add_argument("--file")
    sp.set_defaults(func=cmd_update_block)

    sp = sub.add_parser("delete-blocks", help="Delete blocks by ID")
    sp.add_argument("--ids", required=True, help="Comma-separated block IDs")
    sp.set_defaults(func=cmd_delete_blocks)

    sp = sub.add_parser("tasks", help="List tasks by scope")
    sp.add_argument("--scope", required=True, choices=["active", "upcoming", "inbox", "logbook", "document"])
    sp.add_argument("--document-id")
    sp.set_defaults(func=cmd_tasks)

    sp = sub.add_parser("collections", help="List collections")
    sp.add_argument("--document-ids", help="Comma-separated document IDs")
    sp.set_defaults(func=cmd_collections)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
