#!/usr/bin/env python3
"""
bio_canvas.py - Bespoke Publication-Grade Scientific Graphical Abstract SVG Builder ("BioRender-in-Python").

Lets an Agent compose custom, non-boxy Nature/Cell/Science-grade single-page Graphical Abstracts
with true biological & materials spatial geometry (lipid bilayers, transmembrane channels,
eukaryotic cells, nuclei, mitochondria, vesicles, curved signaling pathways, embedded native
vector data charts, and base64 source-image overlays) while AUTOMATICALLY enforcing:
  - 7 canonical Inkscape/Illustrator editable layers (inkscape:groupmode="layer")
  - Live <text>/<tspan> with >= 14 u thumbnail-legible Unicode scientific typography
  - CVD-safe & grayscale-tested palettes (configs/palettes.json)
  - Bidirectional data-source-id provenance + embedded <metadata> + provenance_map.json
"""

from __future__ import annotations

import base64
import json
import math
import mimetypes
import sys
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from ga_composer import (  # noqa: E402
    estimate_text_width,
    format_scientific_text,
    get_palette,
    render_chart_svg,
    svg_text_block,
    wrap_text,
)
from svg_icons import render_icon  # noqa: E402


class BioCanvas:
    """High-craft programmatic builder for bespoke layered editable scientific Graphical Abstracts."""

    def __init__(
        self,
        title: str,
        subtitle: str = "",
        width: int = 1200,
        height: int = 675,
        palette_name: str = "nature_biomed",
        case_id: str = "",
        conditions: str = "",
        sources: Optional[List[Dict[str, Any]]] = None,
        font_family: str = "DejaVu Sans, Arial, Helvetica, Liberation Sans, sans-serif",
        min_fs: float = 14.0,
    ) -> None:
        self.title = format_scientific_text(title)
        self.subtitle = format_scientific_text(subtitle)
        self.w = float(width)
        self.h = float(height)
        self.palette_name = palette_name
        self.palette = get_palette(palette_name)
        self.case_id = case_id
        self.conditions = format_scientific_text(conditions)
        self.sources = list(sources or [])
        self.font_family = font_family
        self.min_fs = max(12.0, float(min_fs))

        self.layer_bg: List[str] = [
            f'  <rect id="canvas-bg" x="0" y="0" width="{self.w:.0f}" height="{self.h:.0f}" fill="#FFFFFF"/>'
        ]
        self.layer_panels: List[str] = []
        self.layer_entities: List[str] = []
        self.layer_charts: List[str] = []
        self.layer_connectors: List[str] = []
        self.layer_annotations: List[str] = []
        self.layer_legends: List[str] = []
        self.legend_entries: List[Dict[str, str]] = []
        self.provenance_elements: List[Dict[str, Any]] = []
        self.uncertainties: List[str] = []

        # Clean, magazine-style top title band (light, airy, high contrast — not a heavy dark PPT bar)
        self.header_h = 66.0 if self.subtitle else 48.0
        self.layer_bg.append(
            f'  <line x1="24" y1="{self.header_h:.1f}" x2="{self.w - 24:.1f}" y2="{self.header_h:.1f}" '
            f'stroke="{self.palette["panel_border"]}" stroke-width="1.5"/>'
        )
        t_lines = wrap_text(self.title, self.w - 48, 21.0, max_lines=1)
        t_svg, _ = svg_text_block(
            "ga-main-title", 24.0, 30.0, t_lines, 21.0,
            self.palette["text_primary"], self.font_family, font_weight="700", role="title"
        )
        self.layer_annotations.append("  " + t_svg)
        if self.subtitle:
            s_lines = wrap_text(self.subtitle, self.w - 48, self.min_fs, max_lines=1)
            s_svg, _ = svg_text_block(
                "ga-subtitle", 24.0, 54.0, s_lines, self.min_fs,
                self.palette["text_secondary"], self.font_family, role="subtitle"
            )
            self.layer_annotations.append("  " + s_svg)

    def add_narrative_zone(
        self,
        zone_id: str,
        role: str,
        title: str,
        x: float,
        y: float,
        w: float,
        h: float,
        step_label: str = "",
        fill: str = "#F8FAFC",
        accent: Optional[str] = None,
        source_id: str = "",
    ) -> None:
        """Add a clean, airy narrative zone tagged with data-narrative-role for 4-pillar QA."""
        role_accents = {
            "problem": self.palette["accent_problem"],
            "method": self.palette["accent_method"],
            "results": self.palette["accent_results"],
            "conclusion": self.palette["accent_conclusion"],
        }
        col = accent or role_accents.get(role.lower(), self.palette["accent_method"])
        src_attr = f' data-source-id="{escape(source_id)}"' if source_id else ""
        self.layer_panels.append(
            f'  <g id="{escape(zone_id)}" data-element-role="panel" data-narrative-role="{escape(role.lower())}"{src_attr}>\n'
            f'    <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="12" '
            f'fill="{escape(fill)}" stroke="{self.palette["panel_border"]}" stroke-width="1.3"/>\n'
            f'    <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="4.5" rx="2" fill="{escape(col)}"/>\n'
            f'  </g>'
        )
        tx = x + 14.0
        if step_label:
            self.layer_panels.append(
                f'  <circle cx="{x + 22:.1f}" cy="{y + 24:.1f}" r="11" fill="{escape(col)}"/>'
            )
            self.layer_annotations.append(
                f'  <text id="{escape(zone_id)}-step" x="{x + 22:.1f}" y="{y + 29:.1f}" '
                f'font-family="{escape(self.font_family)}" font-size="{self.min_fs:.1f}" font-weight="700" '
                f'fill="#FFFFFF" text-anchor="middle">{escape(step_label)}</text>'
            )
            tx = x + 40.0
        title_clean = format_scientific_text(title)
        self.layer_annotations.append(
            f'  <text id="{escape(zone_id)}-title" x="{tx:.1f}" y="{y + 29:.1f}" '
            f'font-family="{escape(self.font_family)}" font-size="16.0" font-weight="700" '
            f'fill="{self.palette["text_primary"]}" data-element-role="panel-title"{src_attr}>{escape(title_clean)}</text>'
        )
        self.provenance_elements.append({
            "element_id": zone_id, "role": role.lower(), "title": title_clean, "source_id": source_id
        })

    def draw_lipid_bilayer(
        self,
        elem_id: str,
        x: float,
        y: float,
        w: float,
        channel_positions: Optional[List[float]] = None,
        color: Optional[str] = None,
        source_id: str = "",
    ) -> None:
        """Draw a stylized phospholipid bilayer with optional transmembrane channel/receptor gaps."""
        col = color or self.palette["accent_method"]
        src_attr = f' data-source-id="{escape(source_id)}"' if source_id else ""
        channels = channel_positions or []
        parts = [f'  <g id="{escape(elem_id)}" data-element-role="lipid-bilayer"{src_attr}>']
        step = 13.0
        cx = x + 7.0
        while cx < x + w - 6.0:
            if any(abs(cx - ch) < 18.0 for ch in channels):
                cx += step
                continue
            parts.append(
                f'    <circle cx="{cx:.1f}" cy="{y:.1f}" r="4.8" fill="{escape(col)}55" stroke="{escape(col)}" stroke-width="1.2"/>'
                f'<line x1="{cx - 1.6:.1f}" y1="{y + 5:.1f}" x2="{cx - 1.6:.1f}" y2="{y + 15:.1f}" stroke="{escape(col)}" stroke-width="1.2"/>'
                f'<line x1="{cx + 1.6:.1f}" y1="{y + 5:.1f}" x2="{cx + 1.6:.1f}" y2="{y + 15:.1f}" stroke="{escape(col)}" stroke-width="1.2"/>'
                f'<circle cx="{cx:.1f}" cy="{y + 32:.1f}" r="4.8" fill="{escape(col)}55" stroke="{escape(col)}" stroke-width="1.2"/>'
                f'<line x1="{cx - 1.6:.1f}" y1="{y + 17:.1f}" x2="{cx - 1.6:.1f}" y2="{y + 27:.1f}" stroke="{escape(col)}" stroke-width="1.2"/>'
                f'<line x1="{cx + 1.6:.1f}" y1="{y + 17:.1f}" x2="{cx + 1.6:.1f}" y2="{y + 27:.1f}" stroke="{escape(col)}" stroke-width="1.2"/>'
            )
            cx += step
        for idx, chx in enumerate(channels):
            parts.append(
                f'    <rect id="{escape(elem_id)}-ch-{idx}" x="{chx - 13:.1f}" y="{y - 10:.1f}" '
                f'width="26" height="52" rx="9" fill="{self.palette["accent_problem"]}35" '
                f'stroke="{self.palette["accent_problem"]}" stroke-width="2.2"/>'
            )
        parts.append("  </g>")
        self.layer_entities.append("\n".join(parts))

    def draw_organelle(
        self,
        elem_id: str,
        kind: str,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        label: str = "",
        color: Optional[str] = None,
        source_id: str = "",
    ) -> None:
        """Draw editable biological organelle (nucleus, mitochondrion, vesicle, cell)."""
        col = color or self.palette["accent_results"]
        src_attr = f' data-source-id="{escape(source_id)}"' if source_id else ""
        k = kind.lower()
        parts = [f'  <g id="{escape(elem_id)}" data-element-role="organelle-{escape(k)}"{src_attr}>']
        if k == "nucleus":
            parts.append(f'    <ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{escape(col)}18" stroke="{escape(col)}" stroke-width="2.4"/>')
            parts.append(f'    <ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx - 5:.1f}" ry="{ry - 5:.1f}" fill="none" stroke="{escape(col)}" stroke-width="1.2" stroke-dasharray="5,3"/>')
        elif k == "mitochondrion":
            parts.append(f'    <ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{escape(col)}20" stroke="{escape(col)}" stroke-width="2.2"/>')
            # Inner cristae wave
            d = (
                f"M {cx - rx * 0.65:.1f},{cy:.1f} "
                f"Q {cx - rx * 0.4:.1f},{cy - ry * 0.55:.1f} {cx - rx * 0.15:.1f},{cy:.1f} "
                f"T {cx + rx * 0.35:.1f},{cy:.1f} T {cx + rx * 0.65:.1f},{cy:.1f}"
            )
            parts.append(f'    <path d="{d}" fill="none" stroke="{escape(col)}" stroke-width="1.8"/>')
        else:
            parts.append(f'    <ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{escape(col)}1A" stroke="{escape(col)}" stroke-width="2.2"/>')
        parts.append("  </g>")
        self.layer_entities.append("\n".join(parts))
        if label:
            lbl = format_scientific_text(label)
            self.layer_annotations.append(
                f'  <text id="{escape(elem_id)}-lbl" x="{cx:.1f}" y="{cy + 5:.1f}" '
                f'font-family="{escape(self.font_family)}" font-size="{self.min_fs:.1f}" font-weight="700" '
                f'fill="{self.palette["text_primary"]}" text-anchor="middle"{src_attr}>{escape(lbl)}</text>'
            )
        self.provenance_elements.append({"element_id": elem_id, "role": f"organelle-{k}", "name": label, "source_id": source_id})

    def draw_node(
        self,
        elem_id: str,
        cx: float,
        cy: float,
        label: str,
        shape: str = "pill",
        color: Optional[str] = None,
        icon: str = "",
        source_id: str = "",
    ) -> Tuple[float, float]:
        """Draw an editable scientific entity node (pill, box, circle) with optional vector icon."""
        col = color or self.palette["accent_method"]
        lbl = format_scientific_text(label)
        src_attr = f' data-source-id="{escape(source_id)}"' if source_id else ""
        icon_pad = 24.0 if icon else 0.0
        nw = max(72.0, estimate_text_width(lbl, self.min_fs) + 22.0 + icon_pad)
        nh = max(32.0, self.min_fs * 2.15)
        if shape == "circle":
            r = max(24.0, nw * 0.45)
            self.layer_entities.append(
                f'  <circle id="{escape(elem_id)}" cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" '
                f'fill="{escape(col)}1E" stroke="{escape(col)}" stroke-width="2.2" data-element-role="bio-node"{src_attr}/>'
            )
            tx = cx
        else:
            rx = nh / 2.0 if shape == "pill" else 7.0
            self.layer_entities.append(
                f'  <rect id="{escape(elem_id)}" x="{cx - nw / 2.0:.1f}" y="{cy - nh / 2.0:.1f}" '
                f'width="{nw:.1f}" height="{nh:.1f}" rx="{rx:.1f}" fill="{escape(col)}1A" '
                f'stroke="{escape(col)}" stroke-width="2.0" data-element-role="bio-node"{src_attr}/>'
            )
            if icon:
                self.layer_entities.append(
                    "  " + render_icon(icon, f"{elem_id}-icon", cx - nw / 2.0 + 6.0, cy - 11.0, size=22.0, primary=col, source_id=source_id)
                )
            tx = cx + (10.0 if icon else 0.0)
        self.layer_annotations.append(
            f'  <text id="{escape(elem_id)}-lbl" x="{tx:.1f}" y="{cy + self.min_fs * 0.36:.1f}" '
            f'font-family="{escape(self.font_family)}" font-size="{self.min_fs:.1f}" font-weight="700" '
            f'fill="{self.palette["text_primary"]}" text-anchor="middle"{src_attr}>{escape(lbl)}</text>'
        )
        self.provenance_elements.append({"element_id": elem_id, "role": "bio-node", "name": lbl, "source_id": source_id})
        return (cx, cy)

    def draw_pathway_arrow(
        self,
        elem_id: str,
        p1: Tuple[float, float],
        p2: Tuple[float, float],
        label: str = "",
        relation: str = "activation",
        curve: float = 0.0,
        color: Optional[str] = None,
        source_id: str = "",
    ) -> None:
        """Draw a straight or curved Bezier causal/signaling arrow with activation or inhibition T-bar."""
        rel = relation.lower()
        col = color or (self.palette["accent_problem"] if rel == "inhibition" else self.palette["accent_method"])
        marker_end = "url(#arrow-inhibit)" if rel == "inhibition" else "url(#arrow-flow)"
        dash = ' stroke-dasharray="5,3"' if rel in ("transport", "hypothesis") else ""
        src_attr = f' data-source-id="{escape(source_id)}"' if source_id else ""
        x1, y1 = p1
        x2, y2 = p2
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy) or 1.0
        if abs(curve) > 1e-3:
            ctrl_x = (x1 + x2) / 2.0 + (-dy / dist) * dist * curve
            ctrl_y = (y1 + y2) / 2.0 + (dx / dist) * dist * curve
            self.layer_connectors.append(
                f'  <path id="{escape(elem_id)}" d="M {x1:.1f},{y1:.1f} Q {ctrl_x:.1f},{ctrl_y:.1f} {x2:.1f},{y2:.1f}" '
                f'fill="none" stroke="{escape(col)}" stroke-width="2.4"{dash} marker-end="{marker_end}" '
                f'data-relation="{escape(rel)}"{src_attr}/>'
            )
            mx = 0.25 * x1 + 0.5 * ctrl_x + 0.25 * x2
            my = 0.25 * y1 + 0.5 * ctrl_y + 0.25 * y2 - 6.0
        else:
            self.layer_connectors.append(
                f'  <line id="{escape(elem_id)}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{escape(col)}" stroke-width="2.4"{dash} marker-end="{marker_end}" '
                f'data-relation="{escape(rel)}"{src_attr}/>'
            )
            mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0 - 6.0
        if label:
            lbl = format_scientific_text(label)
            self.layer_annotations.append(
                f'  <text x="{mx:.1f}" y="{my:.1f}" font-family="{escape(self.font_family)}" '
                f'font-size="{self.min_fs:.1f}" font-weight="600" fill="{escape(col)}" '
                f'text-anchor="middle"{src_attr}>{escape(lbl)}</text>'
            )

    def draw_chart(
        self,
        chart_id: str,
        x: float,
        y: float,
        w: float,
        h: float,
        chart_spec: Dict[str, Any],
        base_dir: Optional[Path] = None,
    ) -> None:
        """Embed a native editable vector data chart directly on the bespoke canvas."""
        geom, ann, leg = render_chart_svg(
            chart_spec, chart_id, x, y, w, h, self.palette, self.font_family, base_dir or Path("."), min_fs=self.min_fs
        )
        self.layer_charts.append("  " + geom)
        self.layer_annotations.append("  " + ann)
        seen = {e.get("label") for e in self.legend_entries}
        for item in leg:
            if item["label"] not in seen:
                self.legend_entries.append(item)
                seen.add(item["label"])
        self.provenance_elements.append({
            "element_id": chart_id, "role": "chart", "title": chart_spec.get("title", ""), "source_id": str(chart_spec.get("source_id", ""))
        })

    def draw_source_image(
        self,
        elem_id: str,
        x: float,
        y: float,
        w: float,
        h: float,
        image_path: Path,
        source_id: str = "",
        crop: Optional[List[float]] = None,
    ) -> None:
        """Embed a primary biological/microscopy image as base64 with aspect ratio preserved."""
        mime, _ = mimetypes.guess_type(str(image_path))
        mime = mime or "image/png"
        b64 = base64.b64encode(image_path.read_bytes()).decode("ascii")
        crop_attr = f' data-crop="{escape(json.dumps(crop))}"' if crop else ""
        src_attr = f' data-source-id="{escape(source_id)}"' if source_id else ""
        self.layer_entities.append(
            f'  <g id="{escape(elem_id)}" data-element-role="source-image"{src_attr}{crop_attr}>\n'
            f'    <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="8" fill="#FFFFFF" stroke="{self.palette["panel_border"]}" stroke-width="1.2"/>\n'
            f'    <image x="{x + 3:.1f}" y="{y + 3:.1f}" width="{w - 6:.1f}" height="{h - 6:.1f}" '
            f'preserveAspectRatio="xMidYMid meet" href="data:{mime};base64,{b64}"/>\n'
            f'  </g>'
        )

    def draw_scale_bar(self, elem_id: str, x: float, y: float, length_px: float, label: str, source_id: str = "") -> None:
        lbl = format_scientific_text(label)
        src_attr = f' data-source-id="{escape(source_id)}"' if source_id else ""
        self.layer_legends.append(
            f'  <g id="{escape(elem_id)}" data-element-role="scale-bar"{src_attr}>'
            f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x + length_px:.1f}" y2="{y:.1f}" stroke="{self.palette["text_primary"]}" stroke-width="3"/>'
            f'<line x1="{x:.1f}" y1="{y - 4:.1f}" x2="{x:.1f}" y2="{y + 4:.1f}" stroke="{self.palette["text_primary"]}" stroke-width="1.5"/>'
            f'<line x1="{x + length_px:.1f}" y1="{y - 4:.1f}" x2="{x + length_px:.1f}" y2="{y + 4:.1f}" stroke="{self.palette["text_primary"]}" stroke-width="1.5"/>'
            f'</g>'
        )
        self.layer_annotations.append(
            f'  <text x="{x + length_px / 2.0:.1f}" y="{y - 6:.1f}" font-family="{escape(self.font_family)}" '
            f'font-size="{self.min_fs:.1f}" font-weight="600" fill="{self.palette["text_primary"]}" text-anchor="middle">{escape(lbl)}</text>'
        )

    def save(self, out_svg: Path, out_provenance: Optional[Path] = None) -> Dict[str, Any]:
        """Emit 7-layer editable SVG + embedded <metadata> + companion provenance_map.json."""
        fy = self.h - 48.0
        self.layer_bg.append(
            f'  <line x1="24" y1="{fy:.1f}" x2="{self.w - 24:.1f}" y2="{fy:.1f}" stroke="{self.palette["panel_border"]}" stroke-width="1"/>'
        )
        lx = 24.0
        if self.legend_entries:
            self.layer_annotations.append(
                f'  <text id="legend-heading" x="{lx:.1f}" y="{fy + 20:.1f}" font-family="{escape(self.font_family)}" '
                f'font-size="{self.min_fs:.1f}" font-weight="700" fill="{self.palette["text_primary"]}">Legend:</text>'
            )
            lx += estimate_text_width("Legend:", self.min_fs) + 12.0
            for idx, item in enumerate(self.legend_entries[:6]):
                col = item.get("color", self.palette["series"][idx % len(self.palette["series"])])
                lab = format_scientific_text(str(item.get("label", "")))
                self.layer_legends.append(f'  <rect x="{lx:.1f}" y="{fy + 10:.1f}" width="14" height="10" rx="2" fill="{escape(col)}"/>')
                self.layer_annotations.append(
                    f'  <text x="{lx + 20:.1f}" y="{fy + 20:.1f}" font-family="{escape(self.font_family)}" '
                    f'font-size="{self.min_fs:.1f}" fill="{self.palette["text_secondary"]}">{escape(lab)}</text>'
                )
                lx += 28.0 + estimate_text_width(lab, self.min_fs) + 14.0

        footer = self.conditions or "Editable Vector Graphical Abstract (BioCanvas + Source-Bound Provenance)"
        f_lines = wrap_text(footer, self.w - 48, self.min_fs, max_lines=1)
        f_svg, _ = svg_text_block(
            "ga-footer-provenance", 24.0, fy + 40.0, f_lines, self.min_fs,
            self.palette["text_muted"], self.font_family, role="provenance-footer"
        )
        self.layer_annotations.append("  " + f_svg)

        prov = {
            "schema": "ga-provenance/v1",
            "engine": "BioCanvas",
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "case_id": self.case_id,
            "palette": self.palette_name,
            "canvas": {"width_px": self.w, "height_px": self.h},
            "sources": self.sources,
            "uncertainties": self.uncertainties,
            "elements": self.provenance_elements,
        }
        meta_escaped = escape(json.dumps(prov, ensure_ascii=False))
        svg_parts = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg"',
            f'     xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"',
            f'     xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"',
            f'     width="{self.w:.0f}" height="{self.h:.0f}" viewBox="0 0 {self.w:.0f} {self.h:.0f}">',
            f'  <title>{escape(self.title)}</title>',
            f'  <metadata id="ga-provenance-metadata">{meta_escaped}</metadata>',
            '  <defs>',
            f'    <marker id="arrow-main" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="{self.palette["text_secondary"]}"/></marker>',
            f'    <marker id="arrow-flow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="{self.palette["accent_method"]}"/></marker>',
            f'    <marker id="arrow-inhibit" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><line x1="8" y1="1" x2="8" y2="9" stroke="{self.palette["accent_problem"]}" stroke-width="2.5"/></marker>',
            '  </defs>',
            '  <g id="layer-background" inkscape:groupmode="layer" inkscape:label="01_Background_and_Grid">',
            *self.layer_bg,
            '  </g>',
            '  <g id="layer-panels" inkscape:groupmode="layer" inkscape:label="02_Narrative_Panels">',
            *self.layer_panels,
            '  </g>',
            '  <g id="layer-entities" inkscape:groupmode="layer" inkscape:label="03_Scientific_Entities_and_Schematics">',
            *self.layer_entities,
            '  </g>',
            '  <g id="layer-charts" inkscape:groupmode="layer" inkscape:label="04_Data_Charts_and_Encodings">',
            *self.layer_charts,
            '  </g>',
            '  <g id="layer-connectors" inkscape:groupmode="layer" inkscape:label="05_Causal_and_Flow_Arrows">',
            *self.layer_connectors,
            '  </g>',
            '  <g id="layer-annotations" inkscape:groupmode="layer" inkscape:label="06_Live_Text_and_Annotations">',
            *self.layer_annotations,
            '  </g>',
            '  <g id="layer-legends" inkscape:groupmode="layer" inkscape:label="07_Legends_Scales_and_Provenance">',
            *self.layer_legends,
            '  </g>',
            '</svg>',
        ]
        out_svg.parent.mkdir(parents=True, exist_ok=True)
        out_svg.write_text("\n".join(svg_parts) + "\n", encoding="utf-8")
        prov_path = out_provenance or out_svg.with_name("provenance_map.json")
        prov_path.parent.mkdir(parents=True, exist_ok=True)
        prov_path.write_text(json.dumps(prov, indent=2, ensure_ascii=False), encoding="utf-8")
        return prov
