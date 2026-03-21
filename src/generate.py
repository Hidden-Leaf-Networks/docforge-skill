#!/usr/bin/env python3
"""DocForge Skill — Python document generator.

Wraps the docforge library to convert markdown files into professional
PDF or Word documents with configurable theming.

Usage:
    python generate.py generate --input file.md --output file.pdf [--theme hln]
    python generate.py generate --input file.md --output file.pdf --title "My Doc" --author "Tre"
    python generate.py --self-test
"""

import argparse
import json
import os
import sys
from pathlib import Path

# Add src/ to Python path so bundled docforge is importable
sys.path.insert(0, str(Path(__file__).parent))


def load_theme_config(theme_name: str) -> dict:
    """Load a theme configuration from the themes directory."""
    themes_dir = Path(os.environ.get("DOCFORGE_THEMES_DIR", Path(__file__).parent.parent / "themes"))
    theme_file = themes_dir / f"{theme_name}.json"

    if not theme_file.exists():
        available = [f.stem for f in themes_dir.glob("*.json")]
        print(f"[docforge] Theme '{theme_name}' not found. Available: {', '.join(available)}", file=sys.stderr)
        sys.exit(1)

    with open(theme_file, "r") as f:
        return json.load(f)


def extract_metadata_from_markdown(content: str) -> dict:
    """Extract frontmatter-style metadata from markdown content.

    Looks for YAML-style frontmatter between --- delimiters,
    and also parses # Title as the document title if no frontmatter title.
    """
    metadata = {}
    lines = content.split("\n")

    # Check for frontmatter
    if lines and lines[0].strip() == "---":
        end_idx = None
        for i, line in enumerate(lines[1:], 1):
            if line.strip() == "---":
                end_idx = i
                break
        if end_idx:
            for line in lines[1:end_idx]:
                if ":" in line:
                    key, _, value = line.partition(":")
                    metadata[key.strip().lower()] = value.strip()

    # If no title in frontmatter, use first # heading
    if "title" not in metadata:
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("# ") and not stripped.startswith("## "):
                metadata["title"] = stripped[2:].strip()
                break

    return metadata


def strip_frontmatter(content: str) -> str:
    """Remove YAML frontmatter from markdown content."""
    lines = content.split("\n")
    if lines and lines[0].strip() == "---":
        for i, line in enumerate(lines[1:], 1):
            if line.strip() == "---":
                return "\n".join(lines[i + 1:]).strip()
    return content


def generate_pdf(input_path: str, output_path: str, theme_config: dict,
                 title: str | None = None, subtitle: str | None = None,
                 author: str | None = None, organization: str | None = None):
    """Generate a PDF document from a markdown file."""
    from docforge import DocumentGenerator, Theme

    content = Path(input_path).read_text(encoding="utf-8")

    # Extract metadata from markdown if not provided via args
    md_meta = extract_metadata_from_markdown(content)
    body = strip_frontmatter(content)

    # Resolve metadata: CLI args > frontmatter > theme defaults
    doc_title = title or md_meta.get("title", theme_config.get("default_title", "Document"))
    doc_subtitle = subtitle or md_meta.get("subtitle", "")
    doc_author = author or md_meta.get("author", theme_config.get("default_author", ""))
    doc_org = organization or md_meta.get("organization", theme_config.get("organization", ""))

    # Build theme
    theme_kwargs = {}
    tc = theme_config.get("theme", {})
    for key in ["name", "brand_name", "footer_text", "footer_url",
                "primary", "secondary", "text_dark", "text_gray",
                "grid_color", "bg_light", "font_body", "font_heading",
                "font_italic", "font_mono"]:
        if key in tc:
            theme_kwargs[key] = tc[key]

    # Layout
    layout = theme_config.get("layout", {})
    for key in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
        if key in layout:
            theme_kwargs[key] = layout[key]

    theme = Theme(**theme_kwargs)
    gen = DocumentGenerator(theme=theme)

    metadata = {}
    if doc_author:
        metadata["author"] = doc_author
    if doc_org:
        metadata["organization"] = doc_org
    if md_meta.get("date"):
        metadata["date"] = md_meta["date"]
    if md_meta.get("location"):
        metadata["location"] = md_meta["location"]
    # Auto-detect document type from theme or frontmatter
    doc_type = md_meta.get("document_type", theme_config.get("document_type", ""))
    if doc_type:
        metadata["document_type"] = doc_type

    # Include subtitle in title if provided
    full_title = f"{doc_title}\n{doc_subtitle}" if doc_subtitle else doc_title

    # Use cover page if we have a title, otherwise simple
    use_cover = theme_config.get("use_cover_page", True)

    if use_cover:
        gen.create_pdf(
            output_path,
            title=full_title,
            content=body,
            metadata=metadata,
        )
    else:
        gen.create_simple_pdf(
            output_path,
            title=full_title,
            content=body,
            metadata=metadata,
        )

    print(f"[docforge] Generated: {output_path}")
    return output_path


def generate_word(input_path: str, output_path: str, theme_config: dict,
                  title: str | None = None, subtitle: str | None = None,
                  author: str | None = None, organization: str | None = None):
    """Generate a Word document from a markdown file."""
    from docforge.word import create_word_document

    content = Path(input_path).read_text(encoding="utf-8")
    md_meta = extract_metadata_from_markdown(content)
    body = strip_frontmatter(content)

    doc_title = title or md_meta.get("title", theme_config.get("default_title", "Document"))
    doc_author = author or md_meta.get("author", theme_config.get("default_author", ""))

    create_word_document(
        output_path,
        title=doc_title,
        content=body,
        metadata={"author": doc_author} if doc_author else {},
    )

    print(f"[docforge] Generated: {output_path}")
    return output_path


def self_test():
    """Run a quick self-test to verify docforge is working."""
    import tempfile

    try:
        from docforge import DocumentGenerator, Theme
        print("[docforge] docforge imported successfully")

        theme = Theme(brand_name="Test", primary="#2DD4BF")
        gen = DocumentGenerator(theme=theme)

        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
            gen.create_simple_pdf(
                f.name,
                title="DocForge Skill Self-Test",
                content="## It Works\n\nDocForge skill is configured correctly.",
                metadata={"author": "docforge-skill", "organization": "Hidden Leaf Networks"},
            )
            size = os.path.getsize(f.name)
            os.unlink(f.name)

        print(f"[docforge] Self-test passed — generated {size} byte PDF")
        return True
    except Exception as e:
        print(f"[docforge] Self-test FAILED: {e}", file=sys.stderr)
        return False


def main():
    parser = argparse.ArgumentParser(description="DocForge Skill — document generator")
    parser.add_argument("command", nargs="?", default="generate", choices=["generate"])
    parser.add_argument("--input", "-i", help="Input markdown file path")
    parser.add_argument("--output", "-o", help="Output file path (.pdf or .docx)")
    parser.add_argument("--title", "-t", help="Document title (overrides markdown)")
    parser.add_argument("--subtitle", "-s", help="Document subtitle")
    parser.add_argument("--author", "-a", help="Author name")
    parser.add_argument("--organization", help="Organization name")
    parser.add_argument("--theme", default="hln", help="Theme name (default: hln)")
    parser.add_argument("--format", "-f", choices=["pdf", "word"],
                       help="Output format (auto-detected from extension if omitted)")
    parser.add_argument("--self-test", action="store_true", help="Run self-test")

    args = parser.parse_args()

    if args.self_test:
        success = self_test()
        sys.exit(0 if success else 1)

    if not args.input:
        parser.error("--input is required")
    if not args.output:
        parser.error("--output is required")

    if not Path(args.input).exists():
        print(f"[docforge] Input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    # Auto-detect format from extension
    fmt = args.format
    if not fmt:
        ext = Path(args.output).suffix.lower()
        if ext == ".docx":
            fmt = "word"
        else:
            fmt = "pdf"

    # Ensure output directory exists
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)

    theme_config = load_theme_config(args.theme)

    if fmt == "word":
        generate_word(args.input, args.output, theme_config,
                     title=args.title, subtitle=args.subtitle,
                     author=args.author, organization=args.organization)
    else:
        generate_pdf(args.input, args.output, theme_config,
                    title=args.title, subtitle=args.subtitle,
                    author=args.author, organization=args.organization)


if __name__ == "__main__":
    main()
