import copy

import diagram_critic as dc
import modern_architecture_renderer as mar
from studio_common import read_jsonl


def test_render_exports_all_formats_and_passes(tmp_path):
    res = mar.render(mar.EXAMPLE_SPEC, tmp_path, dpi=300)
    for ext in ("svg", "pdf", "jpg", "geometry"):
        assert res.paths[ext].exists()
    assert "font-family" in res.paths["svg"].read_text(encoding="utf-8")  # text stays text
    assert abs(res.geometry["width_in"] - 7.16) < 1e-6
    gate = dc.critique_geometry(res.geometry, res.paths["jpg"])
    assert gate.passed, gate.summary()
    assert gate.metrics["aesthetic"] >= 95
    stats = dc.raster_stats(res.paths["jpg"])
    assert stats["corner_min"] >= 250 and stats["px_w"] / 7.16 >= 299


def test_dpi_bounds(tmp_path):
    import pytest

    with pytest.raises(ValueError):
        mar.render(mar.EXAMPLE_SPEC, tmp_path, dpi=150)


def test_skip_edges_never_cross_cards(tmp_path):
    res = mar.render(mar.EXAMPLE_SPEC, tmp_path)
    kinds = {(e["src"], e["dst"]): e["kind"] for e in res.geometry["edges"]}
    assert kinds[("meta", "xatt")] == "skip"
    assert not [i for i in dc.check_geometry(res.geometry) if i.rule == "edge-through-box"]


def test_geometry_detects_defects():
    geo = {"width_in": 3.5, "height_in": 2, "target_width_in": 3.5,
           "nodes": [{"id": "a", "kind": "card", "zone": "z", "bbox": [0, 0, 50, 20]},
                     {"id": "b", "kind": "card", "zone": "z", "bbox": [40, 10, 90, 30]}],
           "zones": [],
           "texts": [{"id": "text:a", "bbox": [0, 0, 70, 10], "size": 8}],
           "edges": [{"id": "e0", "src": "x", "dst": "y", "kind": "o",
                      "points": [[100, 0], [100, 100]]},
                     {"id": "e1", "src": "p", "dst": "q", "kind": "o",
                      "points": [[60, 50], [140, 50]]}]}
    rules = {i.rule for i in dc.check_geometry(geo)}
    assert {"box-overlap", "clipped-label", "edge-crossing"} <= rules


def test_refine_repairs_crossed_layout_and_logs_pair(tmp_path, pairs_file):
    bad = copy.deepcopy(mar.EXAMPLE_SPEC)
    bad["name"] = "bad"
    bad["zones"][1]["nodes"].reverse()
    bad["edges"].append({"src": "x", "dst": "att"})
    res = dc.refine(bad, tmp_path, log=True)
    assert res.gate.passed and res.iterations > 1
    rows = read_jsonl(pairs_file)
    assert rows and rows[-1]["category"] == "diagram_aesthetics"


def test_single_column_text_floor(tmp_path):
    spec = {**mar.EXAMPLE_SPEC, "width": "single", "name": "narrow"}
    spec.pop("panel_b")
    res = dc.refine(spec, tmp_path, log=False)
    assert res.render.geometry["min_font_size"] >= 6.0
    assert abs(res.render.geometry["width_in"] - 3.5) < 1e-6
