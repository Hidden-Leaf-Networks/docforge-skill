"""
Configurable document theme system.

Themes define colors, fonts, page layout, and branding. Create custom themes
or use DEFAULT_THEME as a starting point.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase.pdfmetrics import stringWidth


def _relative_luminance(hex_color: str) -> float:
    """WCAG 2.1 relative luminance from a hex color string."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    channels = []
    for c in (r, g, b):
        channels.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast_text_for(bg_hex: str) -> colors.Color:
    """Return white or near-black text depending on background luminance."""
    return colors.white if _relative_luminance(bg_hex) < 0.4 else HexColor("#111827")


@dataclass
class Theme:
    """Document theme configuration.

    All colors accept hex strings (e.g., "#14B8A6") or reportlab Color objects.
    """

    # Identity
    name: str = "default"
    brand_name: str = "DocForge"
    footer_text: str = "Generated with DocForge"
    footer_url: str = ""

    # Colors (hex strings)
    primary: str = "#14B8A6"       # Teal accent
    secondary: str = "#F97316"     # Orange accent
    text_dark: str = "#111827"     # Near-black body text
    text_gray: str = "#374151"     # Dark gray
    grid_color: str = "#D1D5DB"    # Grid/border lines
    bg_light: str = "#F3F4F6"     # Light background

    # Page layout
    page_size: tuple = LETTER
    margin_left: float = 0.85
    margin_right: float = 0.85
    margin_top: float = 0.85
    margin_bottom: float = 0.85

    # Fonts
    font_body: str = "Helvetica"
    font_heading: str = "Helvetica-Bold"
    font_italic: str = "Helvetica-Oblique"
    font_mono: str = "Courier"

    @property
    def primary_color(self) -> colors.Color:
        return HexColor(self.primary)

    @property
    def secondary_color(self) -> colors.Color:
        return HexColor(self.secondary)

    @property
    def text_dark_color(self) -> colors.Color:
        return HexColor(self.text_dark)

    @property
    def text_gray_color(self) -> colors.Color:
        return HexColor(self.text_gray)

    @property
    def grid(self) -> colors.Color:
        return HexColor(self.grid_color)

    @property
    def bg(self) -> colors.Color:
        return HexColor(self.bg_light)

    @property
    def ml(self) -> float:
        return self.margin_left * inch

    @property
    def mr(self) -> float:
        return self.margin_right * inch

    @property
    def mt(self) -> float:
        return self.margin_top * inch

    @property
    def mb(self) -> float:
        return self.margin_bottom * inch

    @property
    def primary_text_color(self) -> colors.Color:
        """Text color with guaranteed readability on a white background."""
        lum = _relative_luminance(self.primary)
        if lum > 0.4:
            return HexColor(self.text_dark)
        return self.primary_color

    @property
    def table_header_text(self) -> colors.Color:
        """Text color for table headers (sits on primary background)."""
        return contrast_text_for(self.primary)

    def full_footer(self) -> str:
        if self.footer_url:
            return f"{self.footer_text} | {self.footer_url}"
        return self.footer_text


DEFAULT_THEME = Theme()


def build_styles(theme: Theme | None = None) -> dict[str, ParagraphStyle]:
    """Build paragraph styles from a theme."""
    t = theme or DEFAULT_THEME
    base = getSampleStyleSheet()
    styles: dict[str, ParagraphStyle] = {}

    styles["Body"] = ParagraphStyle(
        "ForgeBody",
        parent=base["BodyText"],
        fontName=t.font_body,
        fontSize=10,
        leading=14.5,
        textColor=t.text_dark_color,
        spaceAfter=8,
        alignment=TA_JUSTIFY,
    )

    styles["H1"] = ParagraphStyle(
        "ForgeH1",
        parent=base["Heading1"],
        fontName=t.font_heading,
        fontSize=20,
        leading=24,
        textColor=t.text_dark_color,
        spaceAfter=10,
    )

    styles["H2"] = ParagraphStyle(
        "ForgeH2",
        parent=base["Heading2"],
        fontName=t.font_heading,
        fontSize=13,
        leading=17,
        textColor=t.primary_text_color,
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True,
    )

    styles["H3"] = ParagraphStyle(
        "ForgeH3",
        parent=base["Heading3"],
        fontName=t.font_heading,
        fontSize=11,
        leading=14,
        textColor=t.text_dark_color,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True,
    )

    styles["Meta"] = ParagraphStyle(
        "ForgeMeta",
        parent=base["BodyText"],
        fontName=t.font_body,
        fontSize=10,
        leading=13,
        textColor=t.text_gray_color,
        alignment=TA_CENTER,
        spaceAfter=6,
    )

    styles["CoverTitle"] = ParagraphStyle(
        "ForgeCoverTitle",
        parent=base["Title"],
        fontName=t.font_heading,
        fontSize=26,
        leading=32,
        textColor=t.text_dark_color,
        alignment=TA_CENTER,
        spaceAfter=12,
    )

    styles["CoverTagline"] = ParagraphStyle(
        "ForgeCoverTagline",
        parent=base["BodyText"],
        fontName=t.font_italic,
        fontSize=12,
        leading=15,
        textColor=t.text_gray_color,
        alignment=TA_CENTER,
    )

    styles["DocType"] = ParagraphStyle(
        "ForgeDocType",
        parent=base["BodyText"],
        fontName=t.font_heading,
        fontSize=11,
        leading=14,
        textColor=t.primary_text_color,
        alignment=TA_CENTER,
        spaceBefore=8,
        spaceAfter=4,
    )

    styles["Bullet"] = ParagraphStyle(
        "ForgeBullet",
        parent=styles["Body"],
        leftIndent=22,
        bulletIndent=10,
        spaceAfter=4,
        alignment=TA_LEFT,
    )

    styles["Callout"] = ParagraphStyle(
        "ForgeCallout",
        parent=base["BodyText"],
        fontName=t.font_italic,
        fontSize=10.5,
        leading=14,
        textColor=t.text_gray_color,
        leftIndent=20,
        rightIndent=20,
        spaceBefore=10,
        spaceAfter=10,
        borderColor=t.primary_color,
        borderWidth=2,
        borderPadding=10,
    )

    return styles


def table_style(theme: Theme | None = None) -> list:
    """Professional table style with themed header."""
    t = theme or DEFAULT_THEME
    return [
        ("BACKGROUND", (0, 0), (-1, 0), t.primary_color),
        ("TEXTCOLOR", (0, 0), (-1, 0), t.table_header_text),
        ("FONTNAME", (0, 0), (-1, 0), t.font_heading),
        ("FONTSIZE", (0, 0), (-1, 0), 10),
        ("ALIGN", (0, 0), (-1, 0), "LEFT"),
        ("GRID", (0, 0), (-1, -1), 0.75, t.grid),
        ("FONTSIZE", (0, 1), (-1, -1), 9.5),
        ("FONTNAME", (0, 1), (-1, -1), t.font_body),
        ("BACKGROUND", (0, 1), (-1, -1), colors.white),
        ("TEXTCOLOR", (0, 1), (-1, -1), t.text_dark_color),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, t.bg]),
    ]


def simple_table_style(theme: Theme | None = None) -> list:
    """Simpler table style without alternating rows."""
    t = theme or DEFAULT_THEME
    return [
        ("BACKGROUND", (0, 0), (-1, 0), t.primary_color),
        ("TEXTCOLOR", (0, 0), (-1, 0), t.table_header_text),
        ("FONTNAME", (0, 0), (-1, 0), t.font_heading),
        ("FONTSIZE", (0, 0), (-1, 0), 10),
        ("ALIGN", (0, 0), (-1, 0), "LEFT"),
        ("GRID", (0, 0), (-1, -1), 0.5, t.grid),
        ("FONTSIZE", (0, 1), (-1, -1), 9.5),
        ("FONTNAME", (0, 1), (-1, -1), t.font_body),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]


def draw_footer(canvas, doc, theme: Theme | None = None):
    """Draw footer with page number on standard pages."""
    t = theme or DEFAULT_THEME
    canvas.saveState()

    y = t.mb - 0.18 * inch
    canvas.setStrokeColor(t.grid)
    canvas.setLineWidth(0.5)
    canvas.line(t.ml, y, doc.pagesize[0] - t.mr, y)

    canvas.setFillColor(HexColor("#6B7280"))
    canvas.setFont(t.font_body, 8.5)
    canvas.drawString(t.ml, t.mb - 0.35 * inch, t.footer_text)

    page_str = f"Page {doc.page}"
    w = stringWidth(page_str, t.font_body, 8.5)
    canvas.drawString(doc.pagesize[0] - t.mr - w, t.mb - 0.35 * inch, page_str)

    canvas.restoreState()


def draw_cover_footer(canvas, doc, theme: Theme | None = None):
    """Footer for cover page (no page number, centered branding)."""
    t = theme or DEFAULT_THEME
    canvas.saveState()

    y = t.mb - 0.18 * inch
    canvas.setStrokeColor(t.primary_color)
    canvas.setLineWidth(1)
    canvas.line(t.ml, y, doc.pagesize[0] - t.mr, y)

    canvas.setFillColor(t.text_gray_color)
    canvas.setFont(t.font_body, 9)

    footer = t.full_footer()
    w = stringWidth(footer, t.font_body, 9)
    x = (doc.pagesize[0] - w) / 2
    canvas.drawString(x, t.mb - 0.35 * inch, footer)

    canvas.restoreState()
