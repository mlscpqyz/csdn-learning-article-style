from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


SLUG_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?$")
ASSET_FORMATS = ("png", "svg", "webp")


def validate_slug(value: str, field: str) -> None:
    if not SLUG_RE.fullmatch(value):
        raise ValueError(
            f"{field} must be a lowercase public slug containing only letters, "
            "digits, and internal hyphens"
        )


def prepare_under_root(
    root: Path,
    topic: str,
    article_name: str,
    asset_format: str,
    fallback_used: bool,
) -> dict[str, object]:
    if root.exists() and not root.is_dir():
        raise NotADirectoryError(f"article root is not a directory: {root}")

    article_dir = root / topic
    assets_dir = article_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    probe = assets_dir / ".codex-write-probe"
    try:
        probe.write_text("ok", encoding="ascii")
    finally:
        probe.unlink(missing_ok=True)

    return {
        "article_dir": str(article_dir.resolve()),
        "assets_dir": str(assets_dir.resolve()),
        "markdown_path": str((article_dir / f"{article_name}.md").resolve()),
        "asset_format": asset_format,
        "fallback_used": fallback_used,
    }


def prepare_article(
    topic: str,
    article_name: str,
    preferred_root: Path,
    fallback_root: Path,
    asset_format: str = "png",
) -> dict[str, object]:
    validate_slug(topic, "topic")
    validate_slug(article_name, "article_name")
    if asset_format not in ASSET_FORMATS:
        raise ValueError(f"asset_format must be one of: {', '.join(ASSET_FORMATS)}")

    try:
        return prepare_under_root(
            preferred_root,
            topic,
            article_name,
            asset_format,
            fallback_used=False,
        )
    except OSError:
        return prepare_under_root(
            fallback_root,
            topic,
            article_name,
            asset_format,
            fallback_used=True,
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Prepare a writable article directory without creating the draft."
    )
    parser.add_argument("topic")
    parser.add_argument("article_name")
    parser.add_argument("--preferred-root", type=Path, required=True)
    parser.add_argument("--fallback-root", type=Path, required=True)
    parser.add_argument("--asset-format", choices=ASSET_FORMATS, default="png")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        result = prepare_article(
            topic=args.topic,
            article_name=args.article_name,
            preferred_root=args.preferred_root,
            fallback_root=args.fallback_root,
            asset_format=args.asset_format,
        )
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}")
        return 1

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
