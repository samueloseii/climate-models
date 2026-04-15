"""
Regression tests for Jupyter notebooks.

Executes each notebook end-to-end and verifies that:
  1. All cells run without raising exceptions.
  2. Expected outputs are produced (e.g. printed text, plots).
"""

import os
import re

import nbformat
import pytest
from nbclient import NotebookClient

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _execute_notebook(notebook_path: str) -> nbformat.NotebookNode:
    """Execute a notebook and return the executed NotebookNode."""
    nb = nbformat.read(notebook_path, as_version=4)
    client = NotebookClient(
        nb,
        timeout=120,
        kernel_name="python3",
        resources={"metadata": {"path": os.path.dirname(notebook_path)}},
    )
    client.execute()
    return nb


# ---------------------------------------------------------------------------
# clime1.ipynb
# ---------------------------------------------------------------------------

class TestClime1Notebook:
    """Regression tests for clime1.ipynb."""

    NOTEBOOK = os.path.join(REPO_ROOT, "clime1.ipynb")

    @pytest.fixture(scope="class")
    def executed_notebook(self):
        """Execute clime1.ipynb once and share the result across all tests."""
        assert os.path.exists(self.NOTEBOOK), (
            f"Notebook not found: {self.NOTEBOOK}"
        )
        return _execute_notebook(self.NOTEBOOK)

    def test_all_cells_execute_without_errors(self, executed_notebook):
        """Every code cell must complete without raising an error."""
        for idx, cell in enumerate(executed_notebook.cells):
            if cell.cell_type != "code":
                continue
            for output in cell.outputs:
                assert output.output_type != "error", (
                    f"Cell {idx} raised {output.ename}: {output.evalue}"
                )

    def test_dataframe_head_is_printed(self, executed_notebook):
        """The notebook should print the first rows of the DataFrame.

        We expect columns: Year, Temperature, Rainfall, Heatwave.
        """
        stream_texts = []
        for cell in executed_notebook.cells:
            if cell.cell_type != "code":
                continue
            for output in cell.outputs:
                if output.output_type == "stream" and output.name == "stdout":
                    stream_texts.append(output.text)

        combined = "\n".join(stream_texts)

        for col in ("Year", "Temperature", "Rainfall", "Heatwave"):
            assert col in combined, (
                f"Expected column '{col}' in printed output but got:\n{combined}"
            )

    def test_dataframe_has_five_rows_printed(self, executed_notebook):
        """df.head() should print exactly 5 data rows (indices 0-4)."""
        stream_texts = []
        for cell in executed_notebook.cells:
            if cell.cell_type != "code":
                continue
            for output in cell.outputs:
                if output.output_type == "stream" and output.name == "stdout":
                    stream_texts.append(output.text)

        combined = "\n".join(stream_texts)

        # Each data row starts with an integer index (0 through 4)
        data_rows = re.findall(r"^\s*\d+\s+\d+", combined, re.MULTILINE)
        assert len(data_rows) == 5, (
            f"Expected 5 data rows from df.head(), found {len(data_rows)}:\n{combined}"
        )

    def test_plot_is_generated(self, executed_notebook):
        """The notebook should produce at least one plot (display_data with image/png)."""
        found_plot = False
        for cell in executed_notebook.cells:
            if cell.cell_type != "code":
                continue
            for output in cell.outputs:
                if output.output_type == "display_data" and "image/png" in output.data:
                    found_plot = True
                    break
            if found_plot:
                break

        assert found_plot, "Expected at least one plot output (image/png) but none was found."


# ---------------------------------------------------------------------------
# Assignment1.ipynb
# ---------------------------------------------------------------------------

class TestAssignment1Notebook:
    """Regression tests for Assignment1.ipynb."""

    NOTEBOOK = os.path.join(REPO_ROOT, "Assignment1.ipynb")

    @pytest.fixture(scope="class")
    def executed_notebook(self):
        """Execute Assignment1.ipynb once and share the result across all tests."""
        if not os.path.exists(self.NOTEBOOK):
            pytest.skip(
                f"Assignment1.ipynb not found at {self.NOTEBOOK}. "
                "Skipping until the notebook is added to the repository."
            )
        return _execute_notebook(self.NOTEBOOK)

    def test_all_cells_execute_without_errors(self, executed_notebook):
        """Every code cell must complete without raising an error."""
        for idx, cell in enumerate(executed_notebook.cells):
            if cell.cell_type != "code":
                continue
            for output in cell.outputs:
                assert output.output_type != "error", (
                    f"Cell {idx} raised {output.ename}: {output.evalue}"
                )

    def test_has_code_cells(self, executed_notebook):
        """The notebook should contain at least one code cell."""
        code_cells = [c for c in executed_notebook.cells if c.cell_type == "code"]
        assert len(code_cells) > 0, "Assignment1.ipynb has no code cells."

    def test_produces_output(self, executed_notebook):
        """At least one code cell should produce some output."""
        has_output = False
        for cell in executed_notebook.cells:
            if cell.cell_type != "code":
                continue
            if cell.outputs:
                has_output = True
                break
        assert has_output, "No code cell in Assignment1.ipynb produced any output."
