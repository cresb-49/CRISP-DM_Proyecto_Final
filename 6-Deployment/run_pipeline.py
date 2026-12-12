#!/usr/bin/env python3
"""Ejecuta la cadena de notebooks, genera un PDF de resultados y carga el DW."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
)


ROOT = Path(os.getenv("PIPELINE_ROOT", Path(__file__).resolve().parents[1])).resolve()
ARTIFACTS = Path(
    os.getenv("PIPELINE_ARTIFACTS", ROOT / "6-Deployment" / "results")
).resolve()
NOTEBOOKS = [
    ROOT / "2-Data Understanding" / "01_Transformacion_CSV_Parquet.ipynb",
    ROOT / "3-Data Preparation" / "01_Exploracion_Calidad.ipynb",
    ROOT / "3-Data Preparation" / "02_etl.ipynb",
]


def execute_notebook(source: Path, destination: Path) -> None:
    if not source.is_file():
        raise FileNotFoundError(f"No se encontró el notebook: {source}")
    if destination.is_file():
        print(
            f"\n== Reutilizando {destination.relative_to(ROOT)} (ya existe) ==",
            flush=True,
        )
        return
    command = [
        sys.executable,
        "-m",
        "nbconvert",
        "--to",
        "notebook",
        "--execute",
        "--ExecutePreprocessor.timeout=-1",
        "--ExecutePreprocessor.allow_errors=False",
        "--output",
        destination.name,
        "--output-dir",
        str(destination.parent),
        str(source),
    ]
    print(f"\n== Ejecutando {source.relative_to(ROOT)} ==", flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def output_text(output: dict) -> str:
    data = output.get("data", {})
    value = data.get("text/plain") or output.get("text", "")
    if isinstance(value, list):
        value = "".join(value)
    if value:
        return str(value)
    if output.get("output_type") == "stream":
        value = output.get("text", "")
        return "".join(value) if isinstance(value, list) else str(value)
    if output.get("output_type") == "error":
        return "\n".join(output.get("traceback", []))
    return ""


def make_pdf(executed_files: list[Path], pdf_path: Path) -> None:
    styles = getSampleStyleSheet()
    styles["Title"].textColor = colors.HexColor("#17365D")
    styles["Heading2"].textColor = colors.HexColor("#1F4E78")
    body = styles["BodyText"]
    body.leading = 13
    story = [
        Paragraph("Resultados del flujo BTS On-Time", styles["Title"]),
        Paragraph(
            "Ejecución de transformación, exploración de calidad y ETL",
            styles["Heading2"],
        ),
        Paragraph(
            f"Generado: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
            body,
        ),
        Spacer(1, 8 * mm),
    ]

    for notebook_path in executed_files:
        notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
        story.append(Paragraph(notebook_path.stem, styles["Heading1"]))
        outputs_added = 0
        for cell_number, cell in enumerate(notebook.get("cells", []), start=1):
            if cell.get("cell_type") != "code":
                continue
            outputs = [
                text.strip()
                for output in cell.get("outputs", [])
                if (text := output_text(output).strip())
            ]
            if not outputs:
                continue
            story.append(Paragraph(f"Celda {cell_number}", styles["Heading3"]))
            for text in outputs:
                # Limitar volcado de tablas grandes y dejar claro que se truncó.
                truncated = len(text) > 12000
                text = text[:12000]
                story.append(
                    Preformatted(
                        text + ("\n[… salida truncada para el PDF …]" if truncated else ""),
                        styles["Code"],
                        maxLineLength=105,
                    )
                )
                story.append(Spacer(1, 3 * mm))
                outputs_added += 1
        if not outputs_added:
            story.append(Paragraph("El notebook no produjo salidas de celda.", body))
        story.append(PageBreak())

    pdf = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        rightMargin=17 * mm,
        leftMargin=17 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title="Resultados del pipeline BTS",
        author="Pipeline Docker Compose",
    )
    pdf.build(story)


def main() -> None:
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    executed: list[Path] = []
    for source in NOTEBOOKS:
        destination = ARTIFACTS / f"{source.stem}.executed.ipynb"
        execute_notebook(source, destination)
        executed.append(destination)

    pdf_path = ARTIFACTS / "resultados_pipeline.pdf"
    if pdf_path.is_file():
        print(f"\nReutilizando PDF existente: {pdf_path}", flush=True)
    else:
        make_pdf(executed, pdf_path)
        print(f"\nPDF generado: {pdf_path}", flush=True)

    # El script usa los Parquet DW producidos por el ETL y conecta a PostgreSQL
    # dentro de la red Compose (DB_HOST=citus).
    loader = ROOT / "6-Deployment" / "load_data.py"
    subprocess.run([sys.executable, str(loader)], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
