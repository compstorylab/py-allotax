"""Tests to ensure proper development of py-allotax."""

import os
import shutil
from xml.etree import ElementTree

import pytest
from py_allotax import allotaxonograph
from py_allotax.render import DASHBOARD_FONTS, to_svg

FORMATS = ("pdf", "svg", "html")
DATA_1 = os.path.join("example_data", "boys_1895.json")
DATA_2 = os.path.join("example_data", "boys_1968.json")


@pytest.mark.parametrize("suffix", [".pdf", ".svg", ".html"])
def test_generation_format_from_extension(suffix, tmp_path):
    out = tmp_path / f"test{suffix}"
    allotaxonograph(
        DATA_1,
        DATA_2,
        "0.17",
        "Baby boy names 1895",
        "Baby boy names 1968",
        output_file=str(out),
    )
    assert out.exists()
    assert out.stat().st_size > 0

    if suffix == ".svg":
        content = out.read_text(encoding="utf-8")
        assert content.lstrip().startswith("<svg")

    if suffix == ".pdf":
        # keep a copy to double check rendering by eye
        shutil.copy(out, "tests/test_pdf.pdf")


def test_generation_explicit_format(tmp_path):
    out = tmp_path / "chart.out"
    allotaxonograph(
        DATA_1, DATA_2, "0.17", output_file=str(out), desired_format="html"
    )
    assert out.exists()
    assert "allotaxonometer-dashboard" in out.read_text(encoding="utf-8")


def test_inline_figure(tmp_path):
    obj = allotaxonograph(DATA_1, DATA_2, "0.17", "1895", "1968")

    # default inline display: static SVG (works in every frontend)
    assert not hasattr(obj, "_repr_html_")
    assert obj._repr_svg_().lstrip().startswith("<svg")

    # opt-in interactive view: iframe mounting the Dashboard from esm.sh
    view = obj.interactive()
    html_repr = view._repr_html_()
    assert html_repr.startswith("<iframe")
    assert "esm.sh/allotaxonometer-ui@" in html_repr
    assert "mount(Dashboard" in html_repr

    html_out = tmp_path / "interactive.html"
    view.save_html(str(html_out))
    assert "mount(Dashboard" in html_out.read_text(encoding="utf-8")

    out = tmp_path / "inline.svg"
    obj.save(str(out))
    assert out.exists() and out.stat().st_size > 0


def test_compute_once_render_many(tmp_path):
    fig = allotaxonograph(DATA_1, DATA_2, "0.17", "1895", "1968")
    assert fig.plot_data["ncells"] > 0
    assert len(fig.plot_data["wordshift"]) > 0

    for fmt in ("svg", "html"):
        out = tmp_path / f"reuse.{fmt}"
        fig.save(str(out))
        assert out.exists() and out.stat().st_size > 0


def test_generate_svg_deprecated_alias(tmp_path):
    from py_allotax import generate_svg

    out = tmp_path / "legacy.html"
    with pytest.warns(DeprecationWarning, match="allotaxonograph"):
        generate_svg(DATA_1, DATA_2, str(out), "0.17", "A", "B", "html")
    assert out.exists()


def test_generate_svg_legacy_module_import():
    import py_allotax
    from py_allotax.generate_svg import generate_svg

    assert callable(generate_svg)
    assert py_allotax.generate_svg is generate_svg


def test_cli_format_from_extension(tmp_path, monkeypatch):
    from py_allotax.allotaxonograph import main

    out = tmp_path / "cli.svg"
    monkeypatch.setattr(
        "sys.argv", ["py-allotax", DATA_1, DATA_2, str(out), "0.17", "A", "B"]
    )
    main()
    assert out.read_text(encoding="utf-8").lstrip().startswith("<svg")


def test_interactive_escapes_script_tags():
    word = "</script><b>"
    fig = allotaxonograph(
        {"types": [word, "b"], "counts": [3, 1]},
        {"types": ["a", "b"], "counts": [1, 3]},
        0.17,
    )
    page = fig.interactive()._page()
    assert word not in page
    assert "\\u003c/script>" in page


def test_infinity_alpha_label():
    svg = allotaxonograph(DATA_1, DATA_2, "Infinity", "A", "B")._repr_svg_()
    assert "α = ∞" in svg


def test_svg_is_valid_xml_with_special_characters():
    words = ["<b>&amp;", "\"quoted\"", "日本語", "it's"]
    fig = allotaxonograph(
        {"types": words, "counts": [4, 3, 2, 1]},
        {"types": words, "counts": [1, 2, 3, 4]},
        0.17, "R&D <1968>", "日本",
    )
    ElementTree.fromstring(fig._repr_svg_())


def test_all_labels_use_the_fonts_replaced_in_the_pdf():
    """to_pdf swaps DASHBOARD_FONTS by exact text; catch any label it would miss."""
    fig = allotaxonograph(DATA_1, DATA_2, "0.17")
    assert "Garamond" not in to_svg(fig.plot_data).replace(DASHBOARD_FONTS, "")


def test_rendering_needs_no_external_programs(tmp_path, monkeypatch):
    monkeypatch.setenv("PATH", "")
    fig = allotaxonograph(DATA_1, DATA_2, "0.17", "1895", "1968")
    for extension in FORMATS:
        fig.save(str(tmp_path / f"chart.{extension}"))
