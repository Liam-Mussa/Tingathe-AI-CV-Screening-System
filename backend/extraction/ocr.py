"""OCR for scanned or photographed documents."""
import os
import shutil
from pathlib import Path

from .documents import ExtractionOutcome


def _tesseract_executable() -> str | None:
    """Find Tesseract on PATH, via configuration, or in its Windows install folder."""
    configured = os.getenv("TESSERACT_CMD")
    if configured:
        configured_path = Path(os.path.expandvars(configured)).expanduser()
        if configured_path.is_file():
            return str(configured_path)
        return shutil.which(configured)

    executable = shutil.which("tesseract")
    if executable:
        return executable

    if os.name == "nt":
        install_roots = {
            os.getenv("ProgramFiles"),
            os.getenv("ProgramFiles(x86)"),
            r"C:\Program Files",
            r"C:\Program Files (x86)",
        }
        for root in install_roots - {None}:
            candidate = Path(root) / "Tesseract-OCR" / "tesseract.exe"
            if candidate.is_file():
                return str(candidate)
    return None


def _ocr_image(image) -> ExtractionOutcome:
    """Run Tesseract over an already-loaded image."""
    try:
        import pytesseract
        from PIL import Image  # noqa: F401 - pytesseract needs PIL to be importable
    except Exception as exc:  # pragma: no cover - depends on the host machine
        return ExtractionOutcome("ocr", "failed", warnings=[f"OCR libraries unavailable: {exc}"])

    executable = _tesseract_executable()
    if not executable:
        return ExtractionOutcome(
            "ocr", "failed",
            warnings=["Tesseract is not installed on the server; document needs manual review"],
        )

    try:
        pytesseract.pytesseract.tesseract_cmd = executable
        data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
    except Exception as exc:
        return ExtractionOutcome("ocr", "failed", warnings=[f"OCR failed: {exc}"])

    raw_words = data.get("text", [])
    line_ids = [
        data.get("block_num", []),
        data.get("par_num", []),
        data.get("line_num", []),
    ]
    lines: list[list[str]] = []
    previous_line = None
    for index, word in enumerate(raw_words):
        if not str(word).strip():
            continue
        line_id = tuple(
            values[index] if index < len(values) else None
            for values in line_ids
        )
        if lines and line_id != previous_line:
            lines.append([])
        if not lines:
            lines.append([])
        lines[-1].append(str(word).strip())
        previous_line = line_id

    confidences = []
    for raw in data.get("conf", []):
        try:
            value = float(raw)
        except (TypeError, ValueError):
            continue
        if value >= 0:
            confidences.append(value)
    confidence = (sum(confidences) / len(confidences) / 100.0) if confidences else 0.0
    text = "\n".join(" ".join(line) for line in lines)

    if not text.strip():
        return ExtractionOutcome(
            "ocr", "failed", confidence=0.0,
            warnings=["OCR found no readable text in the image"],
        )

    status = "ok" if confidence >= 0.7 else "partial"
    return ExtractionOutcome(
        "ocr", status, text=text, confidence=round(confidence, 3),
        warnings=[] if status == "ok" else ["OCR confidence is low"],
    )


def ocr_image_file(path: Path) -> ExtractionOutcome:
    """OCR a standalone image file (a photo of a CV, for example)."""
    try:
        from PIL import Image

        with Image.open(path) as img:
            image = img.convert("RGB")
    except Exception as exc:
        return ExtractionOutcome("ocr", "failed", warnings=[f"Could not open image: {exc}"])
    return _ocr_image(image)


def ocr_page_image(pdf_path: Path, page_no: int) -> str:
    """Render one PDF page to an image and OCR it. Returns text, never raises."""
    try:
        import pymupdf
    except ImportError:  # pragma: no cover
        import fitz as pymupdf  # type: ignore[no-redef]

    try:
        with pymupdf.open(pdf_path) as doc:
            if page_no < 1 or page_no > len(doc):
                return ""
            page = doc[page_no - 1]
            pixmap = page.get_pixmap(dpi=200)
            image = pixmap.tobytes("png")
    except Exception:
        return ""

    try:
        import io

        from PIL import Image

        with Image.open(io.BytesIO(image)) as img:
            rgb = img.convert("RGB")
    except Exception:
        return ""

    return _ocr_image(rgb).text
