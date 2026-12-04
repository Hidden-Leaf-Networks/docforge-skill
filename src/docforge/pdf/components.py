"""Reusable flowable components for PDF document building."""

from __future__ import annotations

import re

from reportlab.lib.units import inch
from reportlab.platypus import (
    NextPageTemplate,
    PageBreak,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus.flowables import HRFlowable

from docforge.theme import DEFAULT_THEME, Theme, table_style, simple_table_style


def accent_divider(
    theme: Theme | None = None,
    use_secondary: bool = False,
    thickness: int = 2,
    space_before: int = 6,
    space_after: int = 12,
) -> HRFlowable:
    """Themed horizontal divider line."""
    t = theme or DEFAULT_THEME
    color = t.secondary_color if use_secondary else t.primary_color
    return HRFlowable(
        width="100%",
        thickness=thickness,
        color=color,
        spaceBefore=space_before,
        spaceAfter=space_after,
        lineCap="round",
    )


def gray_divider(
    theme: Theme | None = None,
    thickness: int = 1,
    space_before: int = 6,
    space_after: int = 12,
) -> HRFlowable:
    """Subtle gray divider."""
    t = theme or DEFAULT_THEME
    return HRFlowable(
        width="100%",
        thickness=thickness,
        color=t.grid,
        spaceBefore=space_before,
        spaceAfter=space_after,
    )


def cover_page(
    story: list,
    styles: dict,
    title: str,
    doc_type: str,
    date_str: str,
    author: str,
    organization: str,
    location: str = "",
    tagline: str = "",
    theme: Theme | None = None,
) -> None:
    """Build a professional cover page.

    Args:
        story: List to append flowables to.
        styles: Style dictionary from build_styles().
        title: Document title.
        doc_type: Type label (e.g., "BUSINESS PLAN", "REPORT").
        date_str: Formatted date string.
        author: Author name.
        organization: Organization or business name.
        location: Optional location string.
        tagline: Optional tagline for bottom of cover.
        theme: Theme for accent divider.
    """
    t = theme or DEFAULT_THEME

    story.append(Spacer(1, 1.5 * inch))

    # Only show doc_type label if it's meaningful (not generic "DOCUMENT")
    if doc_type and doc_type.upper() != "DOCUMENT":
        story.append(Paragraph(doc_type.upper(), styles["DocType"]))

    # Split title on newline — first part is title, second is subtitle
    title_parts = title.split("\n", 1)
    main_title = title_parts[0].strip()
    subtitle = title_parts[1].strip() if len(title_parts) > 1 else ""

    story.append(Paragraph(main_title, styles["CoverTitle"]))
    if subtitle:
        story.append(Paragraph(subtitle, styles["CoverTagline"]))
        story.append(Spacer(1, 0.1 * inch))
    story.append(accent_divider(t, thickness=3, space_before=8, space_after=20))

    if organization:
        story.append(Paragraph(f"<b>Prepared for:</b> {organization}", styles["Meta"]))
    if location:
        story.append(Paragraph(f"<b>Location:</b> {location}", styles["Meta"]))
    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph(f"<b>Date:</b> {date_str}", styles["Meta"]))
    story.append(Paragraph(f"<b>Prepared by:</b> {author}", styles["Meta"]))

    if tagline:
        story.append(Spacer(1, 0.6 * inch))
        story.append(Paragraph(tagline, styles["CoverTagline"]))

    story.append(NextPageTemplate("Standard"))
    story.append(PageBreak())


def section_header(
    story: list,
    styles: dict,
    title: str,
    new_page: bool = True,
    theme: Theme | None = None,
) -> None:
    """Add a section header with themed accent divider."""
    if new_page:
        story.append(PageBreak())
    story.append(Paragraph(title, styles["H2"]))
    story.append(accent_divider(theme, thickness=1.5, space_before=2, space_after=8))


def subsection_header(story: list, styles: dict, title: str) -> None:
    """Add a subsection header. Uses keepWithNext via H3 style."""
    story.append(Paragraph(title, styles["H3"]))


def add_paragraph(story: list, styles: dict, text: str) -> None:
    """Add a body paragraph."""
    story.append(Paragraph(text, styles["Body"]))


def add_bullet_list(story: list, styles: dict, items: list[str]) -> None:
    """Add a bulleted list."""
    for item in items:
        story.append(Paragraph(f"<bullet>&bull;</bullet> {item}", styles["Bullet"]))


def add_numbered_list(story: list, styles: dict, items: list[str]) -> None:
    """Add a numbered list."""
    for i, item in enumerate(items, 1):
        story.append(Paragraph(f"<b>{i}.</b> {item}", styles["Bullet"]))


def add_table(
    story: list,
    data: list[list],
    col_widths: list | None = None,
    style: str = "standard",
    theme: Theme | None = None,
) -> None:
    """Add a professionally styled table.

    Args:
        story: List to append flowables to.
        data: 2D list of table data (first row is header).
        col_widths: Optional list of column widths.
        style: "standard" (alternating rows) or "simple".
        theme: Theme for table colors.
    """
    from reportlab.platypus import KeepTogether

    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    ts = simple_table_style(theme) if style == "simple" else table_style(theme)
    tbl.setStyle(TableStyle(ts))

    # Keep small tables (< 12 rows) together on one page
    if len(data) <= 12:
        story.append(KeepTogether([tbl]))
    else:
        story.append(tbl)
    story.append(Spacer(1, 0.1 * inch))


def add_metadata_table(
    story: list,
    metadata_pairs: list[list[str]],
    theme: Theme | None = None,
) -> None:
    """Add a metadata/info table (key-value pairs)."""
    t = theme or DEFAULT_THEME
    tbl = Table(metadata_pairs, colWidths=[1.8 * inch, 4.5 * inch])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), t.grid),
        ("FONTNAME", (0, 0), (0, -1), t.font_heading),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("GRID", (0, 0), (-1, -1), 0.5, t.grid),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 0.15 * inch))


def add_callout(story: list, styles: dict, text: str) -> None:
    """Add a callout/quote block."""
    story.append(Spacer(1, 0.1 * inch))
    story.append(Paragraph(text, styles["Callout"]))
    story.append(Spacer(1, 0.1 * inch))


# ---------------------------------------------------------------------------
# Markdown → ReportLab conversion
# ---------------------------------------------------------------------------


def _wrap_urls(text: str) -> str:
    """Insert zero-width spaces into URLs so ReportLab can line-break them."""
    def _break_url(match):
        url = match.group(0)
        # Insert zero-width space after / and - and _ for wrapping
        broken = url.replace("/", "/\u200b").replace("-", "-\u200b").replace("_", "_\u200b")
        return broken
    return re.sub(r"https?://[^\s<>\"']+", _break_url, text)


def convert_markdown_inline(text: str) -> str:
    """Convert inline markdown to ReportLab XML tags.

    Handles **bold**, *italic*, `code` spans, and URL wrapping.
    """
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)
    text = re.sub(r"`([^`]+)`", r'<font name="Courier">\1</font>', text)
    text = text.replace("---", "")
    text = _wrap_urls(text)
    return text


def _parse_markdown_table(lines: list[str], start_idx: int, story: list,
                          styles: dict, theme: Theme | None = None) -> int:
    """Parse a pipe-delimited markdown table starting at start_idx.

    Returns the index of the first line after the table.
    If the preceding story element is a heading, wraps both together
    to prevent orphaned headings above tables.
    """
    from reportlab.platypus import KeepTogether

    table_lines = []
    idx = start_idx

    while idx < len(lines):
        stripped = lines[idx].strip()
        if not stripped or not stripped.startswith("|"):
            break
        table_lines.append(stripped)
        idx += 1

    if len(table_lines) < 2:
        return start_idx  # Not a valid table

    # Parse rows, skip separator row (|---|---|)
    rows = []
    is_header = True
    for tl in table_lines:
        # Skip separator rows like |---|---|
        cleaned = tl.strip("| ")
        if cleaned and all(c in "-|: " for c in cleaned):
            is_header = False
            continue
        cells = [convert_markdown_inline(c.strip()) for c in tl.strip("|").split("|")]
        if is_header:
            # Use a style that won't override TableStyle TEXTCOLOR
            header_style = ParagraphStyle(
                "TableHeader", parent=styles["Body"],
                textColor=theme.table_header_text if theme else DEFAULT_THEME.table_header_text,
                fontName=theme.font_heading if theme else DEFAULT_THEME.font_heading,
            )
            rows.append([Paragraph(c, header_style) for c in cells])
            is_header = False
        else:
            rows.append([Paragraph(c, styles["Body"]) for c in cells])

    if rows:
        tbl = Table(rows, repeatRows=1)
        ts = table_style(theme)
        tbl.setStyle(TableStyle(ts))

        # If the last story element is a heading, pull it back and wrap together
        if story and hasattr(story[-1], 'style') and story[-1].style.name in ('ForgeH3', 'ForgeH2'):
            heading = story.pop()
            story.append(KeepTogether([heading, Spacer(1, 0.04 * inch), tbl]))
        elif len(rows) <= 12:
            story.append(KeepTogether([tbl]))
        else:
            story.append(tbl)
        story.append(Spacer(1, 0.1 * inch))

    return idx


def parse_markdown_content(
    content: str,
    story: list,
    styles: dict,
    theme: Theme | None = None,
    is_first_after_cover: bool = False,
) -> None:
    """Parse markdown-style content and add to story.

    Handles headings (#/##/###), bold/italic inline formatting,
    bullet points (- or *), numbered lists, horizontal rules,
    pipe-delimited tables, and regular paragraphs.

    Content flows naturally without forced page breaks unless
    a horizontal rule (---) is used as a deliberate section separator.
    """
    lines = content.split("\n")
    current_paragraph: list[str] = []
    list_items: list[str] = []
    list_type: str | None = None
    is_first_heading = True

    def flush_paragraph():
        nonlocal current_paragraph
        if current_paragraph:
            text = " ".join(current_paragraph).strip()
            if text:
                text = convert_markdown_inline(text)
                story.append(Paragraph(text, styles["Body"]))
            current_paragraph = []

    def flush_list():
        nonlocal list_items, list_type
        if list_items:
            formatted = [convert_markdown_inline(item) for item in list_items]
            if list_type == "numbered":
                add_numbered_list(story, styles, formatted)
            else:
                add_bullet_list(story, styles, formatted)
            list_items = []
        list_type = None

    idx = 0
    while idx < len(lines):
        stripped = lines[idx].strip()

        if not stripped:
            flush_paragraph()
            flush_list()
            idx += 1
            continue

        # Horizontal rule — use as a gentle spacer, not a page break
        if stripped in ("---", "***", "___"):
            flush_paragraph()
            flush_list()
            story.append(Spacer(1, 0.15 * inch))
            idx += 1
            continue

        # Pipe-delimited table
        if stripped.startswith("|") and "|" in stripped[1:]:
            flush_paragraph()
            flush_list()
            idx = _parse_markdown_table(lines, idx, story, styles, theme)
            continue

        header_text = stripped.lstrip("#").strip().replace("**", "")

        if stripped.startswith("### "):
            flush_paragraph()
            flush_list()
            subsection_header(story, styles, header_text)
        elif stripped.startswith("## "):
            flush_paragraph()
            flush_list()
            # Never force new page for ## — let content flow
            section_header(story, styles, header_text, new_page=False, theme=theme)
        elif stripped.startswith("# "):
            flush_paragraph()
            flush_list()
            # First # heading after cover flows naturally (no blank page)
            # Subsequent # headings get a page break for clean sections
            if is_first_heading:
                section_header(story, styles, header_text, new_page=False, theme=theme)
                is_first_heading = False
            else:
                section_header(story, styles, header_text, new_page=True, theme=theme)
        elif stripped.startswith("- ") or stripped.startswith("* "):
            flush_paragraph()
            if list_type == "numbered":
                flush_list()
            list_type = "bullet"
            list_items.append(stripped[2:])
        elif re.match(r"^\d+[.)]\s", stripped):
            flush_paragraph()
            if list_type == "bullet":
                flush_list()
            list_type = "numbered"
            list_items.append(re.sub(r"^\d+[.)]\s*", "", stripped))
        else:
            flush_list()
            # Bold standalone line with optional trailing colon → subsection
            bold_header_match = re.match(r"^\*\*(\d+\.\s*)?([^*]+)\*\*:?\s*$", stripped)
            # Bold text followed by regular text on same line → bold paragraph, not header
            bold_para_match = re.match(r"^\*\*([^*]+)\*\*[.:]\s+(.+)$", stripped)
            if bold_para_match:
                flush_paragraph()
                text = f"<b>{bold_para_match.group(1)}.</b> {convert_markdown_inline(bold_para_match.group(2))}"
                story.append(Paragraph(text, styles["Body"]))
            elif bold_header_match:
                flush_paragraph()
                subsection_header(story, styles, bold_header_match.group(2).strip())
            elif stripped.isupper() and len(stripped) < 60 and ":" not in stripped:
                flush_paragraph()
                section_header(story, styles, stripped.title(), new_page=False, theme=theme)
            else:
                current_paragraph.append(stripped)

        idx += 1

    flush_paragraph()
    flush_list()
