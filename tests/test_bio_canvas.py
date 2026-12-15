#!/usr/bin/env python3
"""Unit tests for BioCanvas bespoke biological/materials SVG builder."""

from __future__ import annotations

import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from bio_canvas import BioCanvas  # noqa: E402
from ga_qa_validator import audit_svg  # noqa: E402


class TestBioCanvas(unittest.TestCase):
    def test_bespoke_biological_scene_passes_all_gates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            svg_path = tdir / "bio_ga.svg"
            prov_path = tdir / "provenance_map.json"
            ev_path = tdir / "ev.json"
            ev_path.write_text('{"text": "Control 18.5%, Treated 79.2%"}', encoding="utf-8")

            c = BioCanvas(
                title="Receptor-Mediated Signaling Suppresses Mitochondrial ROS",
                subtitle="Synthetic BioCanvas unit test (10 uM ligand, n = 4)",
                palette_name="nature_biomed",
                case_id="synthetic-biocanvas-01",
                conditions="10 uM ligand, 37 C, n = 4",
                sources=[{"id": "S1", "file": "ev.json", "locator": "line 1"}],
            )
            c.add_narrative_zone("z-prob", "problem", "Problem", 24, 82, 220, 520, step_label="1", source_id="S1")
            c.draw_node("n-ros", 134, 240, "High ROS", shape="box", color="#B91C1C", source_id="S1")

            c.add_narrative_zone("z-mech", "method", "Mechanism", 262, 82, 420, 520, step_label="2", source_id="S1")
            c.draw_lipid_bilayer("mem-1", 278, 200, 388, channel_positions=[472], source_id="S1")
            c.draw_organelle("mito-1", "mitochondrion", 370, 420, 74, 38, label="Mito", source_id="S1")
            c.draw_organelle("nuc-1", "nucleus", 565, 420, 82, 42, label="Nucleus", source_id="S1")
            p1 = c.draw_node("n-lig", 472, 145, "Ligand", shape="pill", source_id="S1")
            p2 = c.draw_node("n-kin", 472, 310, "Kinase", shape="circle", source_id="S1")
            c.draw_pathway_arrow("e-1", (p1[0], p1[1] + 18), (p2[0], p2[1] - 26), label="bind", relation="activation", source_id="S1")
            c.draw_pathway_arrow("e-2", (p2[0] - 26, p2[1] + 14), (390, 380), label="block", relation="inhibition", curve=0.18, source_id="S1")
            c.draw_scale_bar("sb-1", 590, 580, 60, "5 um", source_id="S1")

            c.add_narrative_zone("z-res", "results", "Core Results", 700, 82, 476, 360, step_label="3", source_id="S1")
            c.draw_chart("c-res", 714, 126, 448, 302, {
                "type": "bar",
                "title": "Viability (%)",
                "y_label": "Viability",
                "unit": "%",
                "categories": ["Control", "Treated"],
                "series": [{"name": "Viability", "values": [18.5, 79.2]}],
                "source_id": "S1",
            })
            c.add_narrative_zone("z-conc", "conclusion", "Conclusion", 700, 456, 476, 146, step_label="4", source_id="S1")
            c.draw_node("n-out", 938, 535, "4.3x Survival", shape="pill", color="#0F766E", source_id="S1")

            c.save(svg_path, prov_path)
            raw = svg_path.read_text(encoding="utf-8")
            self.assertIn('data-element-role="lipid-bilayer"', raw)
            self.assertIn('data-element-role="organelle-mitochondrion"', raw)
            self.assertIn("μM", raw)
            self.assertIn("μm", raw)
            root = ET.fromstring(raw)
            layers = [e for e in root.iter() if e.attrib.get("id", "").startswith("layer-")]
            self.assertEqual(len(layers), 7)

            qa = audit_svg(svg_path, None, None, evidence_bundle_path=ev_path)
            self.assertTrue(qa["hard_gate_passed"], qa)
            self.assertTrue(qa["all_gates_passed"], f"Advisory failures: {qa.get('advisory_gate_failures')}")


if __name__ == "__main__":
    unittest.main()
