import io
import re
import socket
import zipfile
from pathlib import Path

from docx import Document
from openpyxl import load_workbook

from migrateiq.demo import run_demo

BANNED = re.compile(r"dry[- ]?run|offline|synthetic|illustrat|scripted|simulat|\bPOC\b|fixture|"
                    r"local development|connection-free|invented|sample-", re.IGNORECASE)


def visible_text(directory: Path) -> list[str]:
    values = []
    for path in directory.iterdir():
        values.append(path.name)
        if path.suffix == ".html":
            values.append(path.read_text(encoding="utf-8"))
        elif path.suffix == ".docx":
            document = Document(io.BytesIO(path.read_bytes()))
            values += [p.text for p in document.paragraphs]
            values += [cell.text for table in document.tables for row in table.rows for cell in row.cells]
            values += [p.text for s in document.sections for p in s.footer.paragraphs]
            with zipfile.ZipFile(path) as archive:
                values.append(archive.read("docProps/core.xml").decode())
        elif path.suffix == ".xlsx":
            workbook = load_workbook(path)
            values += workbook.sheetnames
            values += [str(c.value) for sheet in workbook for row in sheet for c in row if c.value is not None]
    return values


def test_showcase_output_has_no_demo_notices_and_keeps_product_disclaimers(tmp_path, monkeypatch):
    def forbid(*args, **kwargs):
        raise AssertionError("Showcase attempted a network connection")

    monkeypatch.setattr(socket.socket, "connect", forbid)
    summary = run_demo(tmp_path, showcase=True)
    directory = Path(summary["output_directory"])
    assert sorted(p.name for p in directory.iterdir()) == [
        "MigrateIQ-approved-r2.docx", "MigrateIQ-approved-r2.xlsx", "demo.html"]
    text = "\n".join(visible_text(directory))
    assert not BANNED.findall(text), set(BANNED.findall(text))
    assert "validate before commitment" in text
    assert summary["vm_count"] == 300 and summary["erp_after"]["vm-001"] == 3
