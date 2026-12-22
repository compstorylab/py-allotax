# Allotaxonometer through Python


<p align="center">
  <img src="Allotax.png" alt="Allotax icon" width="300px"/>
</p>
<p align="center" style="font-size: 10px; color: gray;">
  <i>Allotax icon created by Julia W. Zimmerman</i>
</p>

The `py-allotax` implements a python interface to the `allotaxonometer-ui` library. This tool provides a way for users to input data and arguments and receive back a saved plot! The tool is designed to be used in a command line or in a python notebook in a few lines of code (see usage instructions at the bottom).

Everything runs inside Python: the computation uses [allotax](https://pypi.org/project/allotax/), the Rust core shared with the allotaxonometer web app, and the chart code from the web app is bundled with the package. There is no need to install `node`, `npm` or a browser.


<div style="clear: both;"></div>
<br>

Table of contents:
- [Installation](#installation)
- [Usage instructions](#usage-instructions)
- [Developer Notes](#developer-notes)
- [Frequent questions or issues](#frequent-questions-or-issues)
- [Repo structure notes](#repo-structure-notes)
- [Resources](#resources)



## Installation

From a local (your computer) coding environment:

1. Requires `python3.11` or greater.

1. Activate your desired python environment.

1. Install package:
    ```bash
    pip3 install py-allotax
    ```


## Usage instructions

If working in a python notebook or script, you can install the package and use the function directly. Example data must be downloaded from the `example_data` directory to run the example below and those found in the `examples.ipynb`. [boys 2022](example_data/boys_2022.csv) and [boys 2023](example_data/boys_2023.json) are the examples used below.

```python
from py_allotax import allotaxonograph

allotaxonograph(
    "example_data/boys_2022.json",
    "example_data/boys_2023.json",
    "0.17", "Boys 2022", "Boys 2023",
    output_file="test.pdf",
)
```

The output format follows the file extension: `.pdf` (one page, sized to the chart), `.svg` (standalone vector file, editable in Illustrator or Inkscape), or `.html` (pass `desired_format` to override). In a Jupyter notebook, omit `output_file` and the chart renders inline in the cell output as a static SVG (works in every frontend, including VS Code):

```python
fig = allotaxonograph(df1, df2, "0.17", "System 1", "System 2")  # displays inline
fig.save("chart.pdf")           # optionally also write any format
fig.interactive()               # interactive Dashboard (hover tooltips), loaded from esm.sh
fig.interactive().save_html("chart_interactive.html")  # or save it and open in a browser
```

The interactive view needs internet at viewing time and a frontend that runs scripts in outputs (JupyterLab, classic notebook). Sandboxed renderers such as VS Code's may block the CDN script — there, use `save_html` and open the file in a browser.

Each system's data can be a path to a `.json` file (a list of records with `types` and `counts` keys), a pandas DataFrame with `types` and `counts` columns, a list of records, or a columnar dict — so `.csv` data is just `pd.read_csv("data.csv")` passed directly:

```python
import pandas as pd
from py_allotax import allotaxonograph

df1, df2 = pd.read_csv("sys1.csv"), pd.read_csv("sys2.csv")
allotaxonograph(df1, df2, "0.17", "System 1", "System 2", output_file="test.svg")
```

To render the same comparison to several formats, keep the figure and call `.save()` repeatedly — computation happens only once:

```python
fig = allotaxonograph(df1, df2, "0.17", "System 1", "System 2")
fig.save("test.pdf")
fig.save("test.svg")
fig.plot_data  # the raw pieces (diamond_counts, wordshift, balance, ...) for custom plotting
```

For RTD data without a plot , call the [allotax](https://pypi.org/project/allotax/) bindings directly — they accept anything with `types` and `counts` columns/keys, so DataFrames work as-is:

```python
import allotax

result = allotax.rank_turbulence_divergence(df1, df2, 0.17)
result["normalization"], result["delta_sum"]
words_df = pd.DataFrame(result["wordshift"])  # type, rank1, rank2, divergence (signed)
```

(Only for a `.json` file path or a list of records do you need to wrap the input: `as_system("data.json")`.) `allotax` also provides `rank_turbulence_divergence_multi_alpha` for sweeping many alphas in parallel — see [its docs](https://pypi.org/project/allotax/).

There is also a command line interface (installed with the package):

```bash
py-allotax data1.json data2.json test.pdf "0.17" "System 1" "System 2" --desired_format pdf
```

If running the example, you can check your result against the [example output](example_charts).

To get help, you can run `?py_allotax.allotaxonograph` in a notebook cell to see argument descriptions.

> [!NOTE] `generate_svg` (the pre-2.0 name) still works as a deprecated alias for `allotaxonograph`.


## Developer Notes
### Dependency Manager
[pdm](https://pdm-project.org/latest/#installation) is required for the build and testing.

### Setup
Once `pdm` is installed, run:
```
pdm sync
```
to install all python dependencies.

### Testing

```
pdm add -e . -dG dev
pdm run test # benchmarks excluded
```
These commands will add the package in editable mode as a development dependency then execute the tests written in the `tests` dir.

### Benchmarking

To benchmark the package:
```
pdm run benchmark
```
These commands will add the package in editable mode as a development dependency then execute the tests written in the `tests` dir.

### Package Build

```bash
pdm build
```

You should see a `.whl` file in the `dist` directory.

### Updating the chart code
The chart is drawn by [allotaxonometer-ui](https://github.com/Vermont-Complex-Systems/allotaxonometer-ui), bundled into `src/py_allotax/dashboard.bundle.js`. Do not edit that file by hand. To use a new version of `allotaxonometer-ui`, change it in `js/package.json`, then rebuild (this is the only step that needs `node`):
```bash
cd js
npm install
npm run build
```
Then run the tests, look at `tests/test_pdf.pdf`, and commit the new bundle.

## Frequent questions or issues

How much data can I run in this tool?
- The py-allotax supports approximately 2 GB of data, but the time to create plots has varied by user. We recommend checking the size of your data files, and if plot generation time is underwhelming, cut rows starting at $n>10$.

I'm getting an error saying "Maximum call stack size exceeded":
- This error means your data is too big for this tool. We recommend subsetting your data by counts > 10. You can do this in a pandas dataframe with this example:
```
df_subset = df[df['counts'] > 10].copy()
```

Will any data format work?
- Each system needs `types` and `counts`. You can pass a `.json` file (list of records), a pandas DataFrame, a list of records, or a columnar dict — no file conversion needed (e.g., `pd.read_csv(...)` output works directly).

Can I use it on a high performance computing (HPC) cluster or Google Colab?
- `pip install py-allotax` should be all you need. Please open an issue if it is not.


Where do I find the output?
- It is at the path you specified (argument provided) when you ran the `allotaxonograph`.


How do I specify the alpha value infinity?
- As the following string: "Infinity".


Which alpha values should I use?
- The publication for allotaxonometry recommends sweeping over this list of alphas:
```
alphas1 = [round(x/12,3) for x in range(0,19)]
alphas2 = [2,3,5]
alpha_list = [0] + alphas1 + alphas2 + ['Infinity']
```


<br>
<br>

Users accessing these tools is our primary goal, so feel free to contact us by submitting an issue in the repo, emailing, or reaching out in one of our Slack spaces. Include these notes on your issue:
1. What exactly you did and steps leading up to it, and
2. Things you may have tried, and
3. The exact error message(s).


## Repo structure notes
- Inside `src`:
    - `allotaxonograph.py` is the main module: it computes the data and has the functions users call.
    - `render.py` draws the chart as HTML, SVG or PDF.
    - `dashboard.bundle.js` is the chart code, built from the `js` folder.
- Outside `src`: you can download `example_data` and `example_charts` and a notebook to run pre-constructed examples that use the library.


## Resources

- [Allotaxonometer-ui main package](https://github.com/Vermont-Complex-Systems/allotaxonometer-ui).
- [Allotaxonometer web app](https://complexstories.uvm.edu/allotaxonometry).
- The work and paper leading to these tools is [here](https://doi.org/10.1140/epjds/s13688-023-00400-x) with another paper describing the [allotaxonometer ecosystem of tools](https://arxiv.org/abs/2506.21808).

