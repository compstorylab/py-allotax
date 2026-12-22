"""Tests to ensure proper development of py-allotax."""

import os
from pathlib import Path

import pytest
from py_allotax import allotaxonograph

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
        content = out.read_text()
        assert content.lstrip().startswith("<svg")

    # save to double check rendering
    allotaxonograph(
        DATA_1,
        DATA_2,
        "0.17",
        "Baby boy names 1895",
        "Baby boy names 1968",
        output_file="tests/test_pdf.pdf"
    )


def test_generation_explicit_format(tmp_path):
    out = tmp_path / "chart.out"
    allotaxonograph(
        DATA_1, DATA_2, "0.17", output_file=str(out), desired_format="html"
    )
    assert out.exists()
    assert "allotaxonometer-dashboard" in out.read_text()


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
    assert "mount(Dashboard" in html_out.read_text()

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
    assert out.read_text().lstrip().startswith("<svg")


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


def test_interrupted_npm_install_is_retried(tmp_path, monkeypatch):
    import subprocess

    from py_allotax.allotaxonograph import _ensure_node_modules

    calls = []

    def fake_run(command, **kwargs):
        calls.append(command)
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(subprocess, "run", fake_run)

    modules = tmp_path / "node_modules"
    modules.mkdir()
    _ensure_node_modules(str(tmp_path))
    assert calls == [["npm", "install"]]

    (modules / ".package-lock.json").write_text("{}")
    _ensure_node_modules(str(tmp_path))
    assert len(calls) == 1
