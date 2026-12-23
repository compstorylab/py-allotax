"""Draw the allotaxonograph as HTML, SVG or PDF, all inside Python.

The chart itself is drawn by the same Svelte `Dashboard` as the web app. It is
bundled into dashboard.bundle.js (see the js/ folder) and run by the JS engine
that comes with `mini-racer`, so users need neither node nor a browser.

The Dashboard returns HTML: four SVG panels plus a few text labels, which a
browser would lay out. `to_svg` places them itself to get one plain SVG, and
`to_pdf` converts that SVG with `typst`.
"""

import json
import re
from html import escape
from importlib import resources

import typst
from py_mini_racer import MiniRacer

CHART_WIDTH = 1360
CHART_HEIGHT = 760

# Top-left corner (x, y) of each panel, in the order the Dashboard draws them.
PANEL_POSITIONS = {
    "diamond": (56, 25),
    "legend": (6, 625),
    "balance": (514, 625),
    "wordshift": (664, 90),
}

LABEL_COLOR = "rgb(140, 140, 140)"

# The fonts the Dashboard asks for, exactly as written in its output.
DASHBOARD_FONTS = (
    "&quot;EB Garamond&quot;, &quot;Garamond&quot;, "
    "&quot;Century Schoolbook L&quot;, &quot;URW Bookman L&quot;, "
    "&quot;Bookman Old Style&quot;, &quot;Times&quot;, serif"
)
# Comes with typst, so PDFs look the same on every machine.
PDF_FONT = "Libertinus Serif"


def to_html(plot_data: dict) -> str:
    """The dashboard as a static web page."""
    return f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>Allotaxonometer Dashboard</title>
</head>
<body style="margin: 0; padding: 20px; font-family: system-ui, sans-serif;">
  {_run_dashboard(plot_data)}
</body>
</html>"""


def to_svg(plot_data: dict) -> str:
    """The dashboard as one standalone SVG."""
    dashboard = _run_dashboard(plot_data)
    panels = re.findall(r"<svg.*?</svg>", dashboard, flags=re.DOTALL)

    placed_panels = [
        panel.replace("<svg", f'<svg x="{x}" y="{y}"', 1)
        for panel, (x, y) in zip(panels, PANEL_POSITIONS.values(), strict=True)
    ]

    title1, title2 = plot_data["title"]
    alpha = "∞" if plot_data["alpha"] == "Infinity" else plot_data["alpha"]
    labels = [
        _label(title1, x=278, y=70, size=16, anchor="end"),
        _label(title2, x=437, y=70, size=16),
        _label("Instrument: Rank-", x=97, y=128),
        _label("Turbulence Divergence", x=97, y=142),
        _label(f"α = {alpha}", x=97, y=163),
    ]

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{CHART_WIDTH}" '
        f'height="{CHART_HEIGHT}" viewBox="0 0 {CHART_WIDTH} {CHART_HEIGHT}">'
        + "".join(placed_panels + labels)
        + "</svg>"
    )


def to_pdf(plot_data: dict) -> bytes:
    """The dashboard as a one-page vector PDF, sized to the chart."""
    svg = to_svg(plot_data).replace(DASHBOARD_FONTS, PDF_FONT)
    page = """
        #set page(width: auto, height: auto, margin: 0pt)
        #image("chart.svg")
    """
    return typst.compile({"main.typ": page.encode(), "chart.svg": svg.encode()})


def js_versions() -> dict:
    """Versions of the JS packages inside the bundle, by package name."""
    return json.loads(_js_engine().eval("JSON.stringify(versions)"))


def _run_dashboard(plot_data: dict) -> str:
    """Run the Svelte Dashboard and return the HTML it produces."""
    return _js_engine().call("renderDashboard", json.dumps(plot_data, allow_nan=False))


def _js_engine() -> MiniRacer:
    """A JS engine with the dashboard loaded (takes about 10 ms).

    Made fresh each time: an engine cannot be shared with forked processes.
    """
    engine = MiniRacer()
    bundle = resources.files("py_allotax").joinpath("dashboard.bundle.js")
    engine.eval(bundle.read_text(encoding="utf-8"))
    return engine


def _label(text: str, x: int, y: int, size: int = 14, anchor: str = "start") -> str:
    return (
        f'<text x="{x}" y="{y}" font-family="{DASHBOARD_FONTS}" font-size="{size}" '
        f'fill="{LABEL_COLOR}" text-anchor="{anchor}">{escape(str(text))}</text>'
    )
