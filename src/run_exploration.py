"""Executa o notebook comentado e só o substitui depois de uma execução bem-sucedida."""

import os
import tempfile
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]


def main():
    path = ROOT / "notebooks/01_delivery_exploration.ipynb"
    notebook = nbformat.read(path, as_version=4)
    client = NotebookClient(
        notebook,
        timeout=180,
        kernel_name="portfolio-dados",
        resources={"metadata": {"path": str(ROOT)}},
    )
    client.execute()
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".ipynb", dir=path.parent, encoding="utf-8", delete=False
    ) as temporary:
        nbformat.write(notebook, temporary)
        temporary_path = temporary.name
    os.replace(temporary_path, path)
    print(f"Notebook executado e validado em {path}")


if __name__ == "__main__":
    main()
