"""
execute_eda.py - Executes EDA_Analysis.ipynb cells directly in Python (no ZMQ hang),
exports all 16 PNG charts to reports/charts/, and embeds real outputs (PNG + Plotly JSON)
into EDA_Analysis.ipynb and notebooks/03_eda_analysis.ipynb.
"""

import os
import io
import json
import base64
import contextlib
from pathlib import Path

# Set Matplotlib cache and non-interactive backend before importing pyplot
BASE_DIR = Path(__file__).resolve().parent.parent
mpl_cache = BASE_DIR / ".matplotlib_cache"
mpl_cache.mkdir(parents=True, exist_ok=True)
os.environ["MPLCONFIGDIR"] = str(mpl_cache)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import plotly.io as pio
import nbformat as nbf


def run_notebook_cells(nb_path: Path):
    """Execute notebook cells and persist generated charts and outputs."""
    with open(nb_path, "r", encoding="utf-8") as f:
        nb = nbf.read(f, as_version=4)

    exec_globals = {"__name__": "__main__"}
    exec_count = 1

    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue

        outputs = []
        stdout_buf = io.StringIO()

        # Hook plt.show and pio.show / Figure.show to capture rich outputs
        captured_figs_mpl = []
        captured_figs_plotly = []

        orig_plt_show = plt.show
        def custom_plt_show(*args, **kwargs):
            """Render Matplotlib figures during notebook execution."""
            fig = plt.gcf()
            buf = io.BytesIO()
            fig.savefig(buf, format="png", bbox_inches="tight", dpi=150)
            buf.seek(0)
            b64 = base64.b64encode(buf.read()).decode("utf-8")
            captured_figs_mpl.append(b64)
            plt.close(fig)

        import plotly.graph_objects as go
        orig_go_show = go.Figure.show
        def custom_go_show(self, *args, **kwargs):
            """Export a Plotly figure as an image for the report."""
            fig_dict = json.loads(pio.to_json(self))
            captured_figs_plotly.append(fig_dict)

        plt.show = custom_plt_show
        go.Figure.show = custom_go_show

        try:
            with contextlib.redirect_stdout(stdout_buf):
                exec(cell["source"], exec_globals)
        finally:
            plt.show = orig_plt_show
            go.Figure.show = orig_go_show

        stdout_text = stdout_buf.getvalue()
        if stdout_text.strip():
            outputs.append(nbf.v4.new_output(output_type="stream", name="stdout", text=stdout_text))

        for fig_dict in captured_figs_plotly:
            outputs.append(nbf.v4.new_output(
                output_type="display_data",
                data={
                    "application/vnd.plotly.v1+json": fig_dict,
                    "text/plain": "<Plotly Figure>"
                },
                metadata={}
            ))

        for b64 in captured_figs_mpl:
            outputs.append(nbf.v4.new_output(
                output_type="display_data",
                data={
                    "image/png": b64,
                    "text/plain": "<Matplotlib Figure>"
                },
                metadata={}
            ))

        cell["outputs"] = outputs
        cell["execution_count"] = exec_count
        exec_count += 1

    return nb


def main():
    """Run this module as a command-line entry point."""
    root_nb = BASE_DIR / "EDA_Analysis.ipynb"
    sub_nb = BASE_DIR / "notebooks" / "03_eda_analysis.ipynb"

    print(f"[*] Executing cells in {root_nb.name}...")
    executed_nb = run_notebook_cells(root_nb)

    with open(root_nb, "w", encoding="utf-8") as f:
        nbf.write(executed_nb, f)
    with open(sub_nb, "w", encoding="utf-8") as f:
        nbf.write(executed_nb, f)

    charts = sorted((BASE_DIR / "reports" / "charts").glob("*.png"))
    print(f"[+] Notebook executed and saved to {root_nb} and {sub_nb}")
    print(f"[+] Exported {len(charts)} PNG charts in reports/charts/:")
    for c in charts:
        print(f"    - {c.name} ({c.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
