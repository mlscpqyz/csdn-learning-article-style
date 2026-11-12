from __future__ import annotations

import argparse
import json
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote


DEFAULT_GREETING = "我是安徽最忧郁程序员无隅"
DEFAULT_HEADING_COLOR = "#1677FF"
REQUIRED_CONTRACT_FIELDS = (
    "purpose",
    "visible_information",
    "takeaway",
    "semantic_validation",
)
VISUAL_CONTRACT_FIELDS = (
    "render_mode",
    "language_policy",
    "complexity_budget",
    "constraint_validation",
    "readability_validation",
)
APPROVAL_FIELDS = (
    "constraint_validation",
    "readability_validation",
    "semantic_validation",
)
APPROVED_VALUES = {"pass", "passed", "true", "ok"}
RENDER_MODES = {
    "generated-raster",
    "deterministic-diagram",
    "screenshot",
    "edited-asset",
}

HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
FONT_TAG_RE = re.compile(r"</?font\b[^>]*>", re.IGNORECASE)
IMAGE_RE = re.compile(r"!\[[^\]]*]\(([^)]+)\)")
PLACEHOLDER_RE = re.compile(r"\[(?:图片|配图)]|(?:图片|配图)占位|TODO", re.IGNORECASE)
FENCE_RE = re.compile(r"```([^\r\n`]*)\r?\n(.*?)```", re.DOTALL)
PRIVATE_PATH_RE = re.compile(
    r"(?:[A-Za-z]:\\Users\\(?!<)[^\\\s`]+\\|"
    r"/Users/(?!<)[^/\s`]+/|/home/(?!<)[^/\s`]+/)",
    re.IGNORECASE,
)
SECRET_RE = re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b")
SECRET_ASSIGNMENT_RE = re.compile(
    r'''\b(?:api[_-]?key|token|password|secret)\b\s*[:=]\s*["']'''
    r'''(?!<|\$\{|YOUR_|EXAMPLE|xxx)([^"']{12,})["']''',
    re.IGNORECASE,
)
VOLATILE_CLAIM_RE = re.compile(
    r"\b(?:config\.toml|review_model|model_reasoning_effort|"
    r"model_provider|base_url|wire_api|Responses API|Codex)\b",
    re.IGNORECASE,
)
OFFICIAL_SOURCE_RE = re.compile(
    r"https://(?:developers\.openai\.com|platform\.openai\.com|"
    r"learn\.chatgpt\.com)(?:/|\b)",
    re.IGNORECASE,
)


@dataclass
class ValidationResult:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def normalized_heading(raw: str) -> str:
    text = FONT_TAG_RE.sub("", raw)
    return text.strip().strip("*_` ")


def normalized_inline(raw: str) -> str:
    return raw.strip().strip("*_` ")


def local_image_target(raw: str) -> str:
    target = raw.strip()
    if target.startswith("<") and ">" in target:
        return target[1 : target.index(">")]
    return target.split(maxsplit=1)[0]


def is_remote_target(target: str) -> bool:
    return bool(re.match(r"^(?:https?:|data:|#)", target, re.IGNORECASE))


def parse_contracts(path: Path, result: ValidationResult) -> dict[str, dict[str, str]]:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        result.errors.append("image contracts file is not valid UTF-8")
        return {}
    except OSError as exc:
        result.errors.append(f"cannot read image contracts file: {exc}")
        return {}

    contracts: dict[str, dict[str, str]] = {}
    current: dict[str, str] | None = None
    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#") or stripped == "images:":
            continue
        if stripped.startswith("- file:"):
            target = stripped.partition(":")[2].strip().strip('"\'')
            current = {"file": target}
            contracts[target.replace("\\", "/")] = current
            continue
        if current is not None and ":" in stripped:
            key, _, value = stripped.partition(":")
            current[key.strip()] = value.strip().strip('"\'')

    return contracts


def validate_fences(text: str, result: ValidationResult) -> None:
    for match in FENCE_RE.finditer(text):
        language = match.group(1).strip().lower().split(maxsplit=1)[0]
        body = match.group(2)
        line = text.count("\n", 0, match.start()) + 1
        if language == "toml":
            try:
                tomllib.loads(body)
            except tomllib.TOMLDecodeError as exc:
                result.errors.append(f"invalid TOML fence at line {line}: {exc}")
        elif language == "json":
            try:
                json.loads(body)
            except json.JSONDecodeError as exc:
                result.errors.append(f"invalid JSON fence at line {line}: {exc.msg}")
        elif language in {"yaml", "yml"}:
            if "\t" in body:
                result.errors.append(f"invalid YAML fence at line {line}: tabs are not allowed")
                continue
            if body.count("[") != body.count("]") or body.count("{") != body.count("}"):
                result.errors.append(
                    f"invalid YAML fence at line {line}: unbalanced collection delimiters"
                )
                continue
            malformed = next(
                (
                    candidate.strip()
                    for candidate in body.splitlines()
                    if candidate.strip()
                    and not candidate.lstrip().startswith(("#", "-", "---", "..."))
                    and ":" not in candidate
                ),
                None,
            )
            if malformed:
                result.errors.append(
                    f"invalid YAML fence at line {line}: expected a mapping entry near {malformed!r}"
                )


def validate_document(
    article: Path,
    *,
    profile: str = "csdn",
    greeting: str | None = None,
    brand: str | None = None,
    headings: list[str] | None = None,
    forbidden: list[str] | None = None,
    heading_color: str | None = None,
    min_images: int | None = None,
    max_images: int | None = None,
    contracts: Path | None = None,
    require_official_sources: bool = False,
) -> ValidationResult:
    result = ValidationResult()
    try:
        text = article.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        result.errors.append("article is not valid UTF-8")
        return result
    except OSError as exc:
        result.errors.append(f"cannot read article: {exc}")
        return result

    if profile == "csdn":
        greeting = DEFAULT_GREETING if greeting is None else greeting
        heading_color = DEFAULT_HEADING_COLOR if heading_color is None else heading_color

    lines = text.splitlines()
    parsed_headings: list[tuple[int, str, str]] = []
    for index, line in enumerate(lines):
        match = HEADING_RE.match(line)
        if match:
            parsed_headings.append((index, match.group(1), match.group(2)))

    h1 = next((item for item in parsed_headings if item[1] == "#"), None)
    if h1 is None:
        result.errors.append("missing H1 title")

    if greeting:
        if text.count(greeting) != 1:
            result.errors.append("greeting must appear exactly once")
        if h1 is not None:
            first_text = next(
                (line.strip() for line in lines[h1[0] + 1 :] if line.strip()), ""
            )
            if normalized_inline(first_text) != greeting:
                result.errors.append("greeting must be the first text after H1")

    if brand and text.count(brand) != 1:
        result.errors.append("brand must appear exactly once and not repeat in the ending")

    normalized = [normalized_heading(item[2]) for item in parsed_headings]
    previous = -1
    for expected in headings or []:
        try:
            current = normalized.index(expected, previous + 1)
        except ValueError:
            result.errors.append(f"missing or out-of-order heading: {expected}")
            continue
        previous = current

    if heading_color:
        color_pattern = re.compile(
            rf'<font\s+color=["\']{re.escape(heading_color)}["\']>', re.IGNORECASE
        )
        for _, _, raw in parsed_headings:
            if not color_pattern.search(raw):
                result.errors.append(
                    f"heading does not use {heading_color}: {normalized_heading(raw)}"
                )

    for term in forbidden or []:
        if term and term in text:
            result.errors.append(f"forbidden term found: {term}")

    if PLACEHOLDER_RE.search(text):
        result.errors.append("unresolved image placeholder found")
    if SECRET_RE.search(text) or SECRET_ASSIGNMENT_RE.search(text):
        result.errors.append("secret-shaped API key found")
    if PRIVATE_PATH_RE.search(text):
        result.errors.append("private absolute path found")

    validate_fences(text, result)

    raw_targets = IMAGE_RE.findall(text)
    targets = [unquote(local_image_target(raw)) for raw in raw_targets]
    normalized_targets = [target.replace("\\", "/") for target in targets]
    if min_images is not None and len(targets) < min_images:
        result.errors.append(f"image count {len(targets)} is below minimum {min_images}")
    if max_images is not None and len(targets) > max_images:
        result.errors.append(f"image count {len(targets)} exceeds maximum {max_images}")

    seen: set[str] = set()
    duplicates: set[str] = set()
    for target in normalized_targets:
        if target in seen:
            duplicates.add(target)
        seen.add(target)
    for target in sorted(duplicates):
        result.errors.append(f"duplicate image reference: {target}")

    local_targets = [target for target in normalized_targets if not is_remote_target(target)]
    for target in local_targets:
        image_path = (article.parent / target).resolve()
        if not image_path.is_file():
            result.errors.append(f"local image does not exist: {target}")
        if profile == "csdn" and image_path.suffix.lower() == ".svg":
            result.warnings.append(
                f"SVG may not publish reliably to CSDN; prefer a verified PNG: {target}"
            )

    if local_targets:
        contract_path = contracts or article.parent / "assets" / "image-contracts.yml"
        contract_items = parse_contracts(contract_path, result)
        for target in sorted(set(local_targets)):
            contract = contract_items.get(target)
            if contract is None:
                result.errors.append(f"missing image contract: {target}")
                continue
            missing_fields = [
                field_name
                for field_name in REQUIRED_CONTRACT_FIELDS
                if not contract.get(field_name, "").strip()
            ]
            if missing_fields:
                result.errors.append(
                    f"incomplete image contract for {target}: {', '.join(missing_fields)}"
                )
                continue

            missing_visual_fields = [
                field_name
                for field_name in VISUAL_CONTRACT_FIELDS
                if not contract.get(field_name, "").strip()
            ]
            if missing_visual_fields:
                result.warnings.append(
                    f"legacy image contract for {target}; missing visual checks: "
                    + ", ".join(missing_visual_fields)
                )
                if contract["semantic_validation"].lower() not in APPROVED_VALUES:
                    result.errors.append(
                        f"image contract field semantic_validation is not approved: {target}"
                    )
                continue

            if contract["render_mode"].lower() not in RENDER_MODES:
                result.errors.append(
                    f"unsupported image render_mode for {target}: {contract['render_mode']}"
                )
            for field_name in APPROVAL_FIELDS:
                if contract[field_name].lower() not in APPROVED_VALUES:
                    result.errors.append(
                        f"image contract field {field_name} is not approved: {target}"
                    )

    if VOLATILE_CLAIM_RE.search(text) and not OFFICIAL_SOURCE_RE.search(text):
        message = "volatile product or configuration claim has no official source link"
        if require_official_sources:
            result.errors.append(message)
        else:
            result.warnings.append(message)

    return result


def validate(args: argparse.Namespace) -> list[str]:
    result = validate_document(
        args.article,
        profile=getattr(args, "profile", "none"),
        greeting=getattr(args, "greeting", None),
        brand=getattr(args, "brand", None),
        headings=getattr(args, "heading", []),
        forbidden=getattr(args, "forbid", []),
        heading_color=getattr(args, "heading_color", None),
        min_images=getattr(args, "min_images", None),
        max_images=getattr(args, "max_images", None),
        contracts=getattr(args, "contracts", None),
        require_official_sources=getattr(args, "require_official_sources", False),
    )
    validate_visual_plan(args, result)
    if getattr(args, "warnings_as_errors", False):
        return result.errors + [f"warning treated as error: {item}" for item in result.warnings]
    return result.errors


def validate_visual_plan(args: argparse.Namespace, result: ValidationResult) -> None:
    if getattr(args, "profile", "csdn") != "csdn":
        return

    min_images = getattr(args, "min_images", None)
    visual_exception = (getattr(args, "visual_exception", None) or "").strip()
    if min_images is None:
        result.errors.append("CSDN validation requires --min-images with the planned visual count")
        return
    if min_images < 0:
        result.errors.append("--min-images cannot be negative")
    elif min_images < 3 and len(visual_exception) < 20:
        result.errors.append(
            "a visual plan below 3 requires --visual-exception with a specific rationale "
            "of at least 20 characters"
        )
    elif min_images >= 3 and visual_exception:
        result.warnings.append("--visual-exception is unnecessary when --min-images is 3 or more")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate a Markdown article contract.")
    parser.add_argument("article", type=Path)
    parser.add_argument("--profile", choices=("csdn", "none"), default="csdn")
    parser.add_argument("--greeting")
    parser.add_argument("--brand")
    parser.add_argument("--heading", action="append", default=[])
    parser.add_argument("--forbid", action="append", default=[])
    parser.add_argument("--heading-color")
    parser.add_argument("--min-images", type=int)
    parser.add_argument("--max-images", type=int)
    parser.add_argument(
        "--visual-exception",
        help="Reason for a visual plan below the default minimum of three images",
    )
    parser.add_argument("--contracts", type=Path)
    parser.add_argument("--require-official-sources", action="store_true")
    parser.add_argument("--warnings-as-errors", action="store_true")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    result = validate_document(
        args.article,
        profile=args.profile,
        greeting=args.greeting,
        brand=args.brand,
        headings=args.heading,
        forbidden=args.forbid,
        heading_color=args.heading_color,
        min_images=args.min_images,
        max_images=args.max_images,
        contracts=args.contracts,
        require_official_sources=args.require_official_sources,
    )
    validate_visual_plan(args, result)
    for warning in result.warnings:
        print(f"WARN: {warning}")
    errors = list(result.errors)
    if args.warnings_as_errors:
        errors.extend(f"warning treated as error: {item}" for item in result.warnings)
    if errors:
        print("FAIL")
        for error in errors:
            print(f"- {error}")
        return 1
    print("PASS: article contract is valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
