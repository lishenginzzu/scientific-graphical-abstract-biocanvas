---
name: scientific-graphical-abstract-biocanvas
description: Author publication-grade, bespoke Nature/Cell/Science-style editable scientific Graphical Abstracts using BioCanvas ("BioRender-in-Python" for lipid bilayers, organelles, curved signaling pathways, embedded native vector charts, and base64 source-image overlays) plus declarative compilation, source-preserving SVG patching, true vector PNG/PDF rendering, and 11-gate QA. Use whenever creating or editing a scientific Graphical Abstract, biological mechanism summary, or TOC graphic.
---

# Scientific Graphical Abstract Skill — BioCanvas Edition (Bespoke Visual Craft + Source-Bound SVG)

This Skill focuses on **publication-grade visual craft without sacrificing scientific accuracy or editability**. Instead of forcing every paper into rigid rectangular PowerPoint cards, it equips the Agent with **`scripts/bio_canvas.py` (`BioCanvas`)** — a lightweight Python SVG scene builder for true biological/materials spatial geometry (lipid bilayers, transmembrane channels, organelles, curved signaling arrows, embedded native vector data charts, and base64 source-image overlays) — backed by our 11-gate automated QA and lossless contract packager.

## Hard Ground-Truth Rules
1. **Raw Files Are Sole Ground Truth**: Parse actual PDFs, CSV/TSV/XLSX tables, and SVGs in `/input` via `scripts/source_extractor.py`. Never trust inaccurate domain labels; log label conflicts in `uncertainties`.
2. **Zero Fabrication**: Never invent missing numbers, p-values, units, or scale bars. Mark missing items `[UNREPORTED]` and log in `uncertainties`.
3. **Editable 7-Layer Vector First**: Always deliver layered SVG (`inkscape:groupmode="layer"`, live `<text>/<tspan>`, `font-size >= 14` on `1200×675`) AND real vector `.png` + 1-page `.pdf` previews.
4. **Contract Fidelity**: `/app/output/result.json` MUST preserve `case_id` and every field in `/input/case.json -> output_contract` via atomic `scripts/contract_packager.py`.
5. **Early Checkpoint**: Save a valid v1 deliverable by step ~15–20, then run 11-gate QA and polish to v2.

## Workflow Path Selection

- **Path 1 — Bespoke `BioCanvas` Scene (PREFERRED for Biological Mechanisms / `figure03` / Complex Systems)**:
  Write `/app/work/build_ga.py` importing `BioCanvas` from `scripts/bio_canvas.py`:
  ```python
  import sys
  from pathlib import Path
  sys.path.insert(0, "/skills/weekly-skill/scripts")
  from bio_canvas import BioCanvas

  c = BioCanvas(title="...", subtitle="...", width=1200, height=675, palette_name="nature_biomed",
                case_id="...", conditions="...", sources=[...])
  c.add_narrative_zone("z-prob", "problem", "Problem", 24, 82, 230, 520, step_label="1", source_id="S1")
  c.add_narrative_zone("z-mech", "method", "Mechanism", 272, 82, 410, 520, step_label="2", source_id="S2")
  c.draw_lipid_bilayer("mem-1", 288, 220, 378, channel_positions=[477], source_id="S2")
  c.draw_organelle("nuc-1", "nucleus", 477, 450, 110, 52, label="Nucleus", source_id="S2")
  p1 = c.draw_node("n-lig", 477, 155, "Ligand", shape="pill", source_id="S2")
  p2 = c.draw_node("n-eff", 477, 330, "Kinase", shape="circle", source_id="S2")
  c.draw_pathway_arrow("e-1", (p1[0], p1[1]+18), (p2[0], p2[1]-26), label="bind", relation="activation", source_id="S2")
  c.add_narrative_zone("z-res", "results", "Core Results", 700, 82, 476, 360, step_label="3", source_id="S3")
  c.draw_chart("res-chart", 714, 126, 448, 302, chart_spec, base_dir=Path("/input"))
  c.add_narrative_zone("z-conc", "conclusion", "Conclusion", 700, 456, 476, 146, step_label="4", source_id="S4")
  c.save(Path("/app/output/graphical_abstract.svg"), Path("/app/output/provenance_map.json"))
  ```
  - Use `c.draw_source_image(...)` for primary biological/microscopy images (base64-embedded, `xMidYMid meet`, never stretched) with vector annotations on top.
  - Use `c.draw_pathway_arrow(..., curve=-0.2)` for curved feedback loops or non-crossing signaling arrows.
  - All Unicode scientific typography (`CO₂`, `Ni-N₄`, `μM`, `±`, `→`) is formatted automatically.
- **Path 2 — Fast Declarative Compilation (`scripts/ga_composer.py`)**:
  Use when a 4-stage, 3-column, 2×2, or side-by-side template in `templates/` fits the paper cleanly (`ga_spec.json` with `schematic` + `chart` + `source_image`).
- **Path 3 — Source-Preserving SVG Edit (`scripts/svg_patcher.py`)**:
  When `/input` provides an existing editable SVG to modify, apply DOM-level patches preserving untouched layers/IDs/styles and emitting SHA-256 `change_log.json`.

## 5-Stage Execution Commands

```bash
# Stage 1: Probe environment, fonts, renderers, and lock output_contract
python "$SKILL_DIR/scripts/env_probe.py" --input-dir /input --work-dir /app/work --out /app/work/env_report.json

# Stage 2: Extract raw PDF/CSV/XLSX/SVG evidence (ignore misleading domain labels)
python "$SKILL_DIR/scripts/source_extractor.py" --input-dir /input --out /app/work/evidence_bundle.json

# Stage 3–4: Run /app/work/build_ga.py (Path 1) OR ga_composer.py (Path 2) OR svg_patcher.py (Path 3)

# Stage 5a: Render true vector PNG + 1-page vector PDF
python "$SKILL_DIR/scripts/ga_render.py" \
  --svg /app/output/graphical_abstract.svg \
  --out-png /app/output/graphical_abstract.png \
  --out-pdf /app/output/graphical_abstract.pdf \
  --scale 2.0 --report /app/work/render_report.json

# Stage 5b: Run 11-gate QA (geometry, CVD, 170mm thumbnail >=5.5pt, SHA-256 freshness, Gate 11 source-number grounding)
python "$SKILL_DIR/scripts/ga_qa_validator.py" \
  --svg /app/output/graphical_abstract.svg \
  --png /app/output/graphical_abstract.png \
  --pdf /app/output/graphical_abstract.pdf \
  --render-report /app/work/render_report.json \
  --evidence-bundle /app/work/evidence_bundle.json \
  --out /app/output/qa_report.json

# Stage 5c: Atomically package result.json preserving ALL original output_contract fields
python "$SKILL_DIR/scripts/contract_packager.py" \
  --case-json /input/case.json \
  --payload /app/work/result_payload.json \
  --qa-report /app/output/qa_report.json \
  --provenance /app/output/provenance_map.json \
  --out /app/output/result.json
```

## Mandatory Visual Polish & Scientific Rigor
- Preserve biological compartments, causal polarity (`→` activation vs `⊣` inhibition), comparators, units, and sample sizes (`n`); never conflate correlation with causation or in vitro with in vivo.
- Keep canvas copy tight (60–90 words outside axis/legend/footer) with the Core Results zone visually dominant (~35% area).
- Fix any hard or advisory QA failure (ungrounded number, overlap, `< 5.5 pt` at 170 mm) in v2, re-render, and log changes in `change_log.json`.

## Self-Tests
Run `python -m unittest discover -s "$SKILL_DIR/tests" -v` (synthetic temporary-directory tests only).
