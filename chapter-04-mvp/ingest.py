"""Small invited-demo PDF pipeline; not a hostile-file sandbox."""
import io
from pathlib import Path
from pypdf import PdfReader
from config import (MAX_UPLOAD_BYTES, MAX_PAGE_STREAM_BYTES, MAX_PAGES,
                    MIN_CHARS, MAX_CHARS)

class IngestError(Exception):
    """A clear refusal before any paid call."""

def extract_resume_text(uploaded_file) -> str:
    if uploaded_file is None:
        raise IngestError("Please upload a PDF.")
    try:
        if isinstance(uploaded_file, (str, Path)):
            with open(uploaded_file, "rb") as f:
                raw = f.read(MAX_UPLOAD_BYTES + 1)
        else:
            uploaded_file.seek(0)
            raw = uploaded_file.read(MAX_UPLOAD_BYTES + 1)
        if len(raw) > MAX_UPLOAD_BYTES:
            raise IngestError("Use a PDF smaller than 2 MiB.")
        reader = PdfReader(io.BytesIO(raw))
        if reader.is_encrypted:
            raise IngestError("Upload a PDF without password protection.")
        if len(reader.pages) > MAX_PAGES:
            raise IngestError(f"Use a resume with at most {MAX_PAGES} pages.")
        parts = []
        for page in reader.pages:
            contents = page.get_contents()
            if contents and len(contents.get_data()) > MAX_PAGE_STREAM_BYTES:
                raise IngestError("This PDF page is too complex. Re-export a simpler PDF.")
            lines = [" ".join(line.split()) for line in (page.extract_text() or "").splitlines()]
            parts.append("\n".join(lines))
            if sum(map(len, parts)) + len(parts) - 1 > MAX_CHARS:
                raise IngestError("The extracted text is too long. Upload a shorter resume; no pages were silently omitted.")
        text = "\n\n".join(parts).strip()
        if len(text) > MAX_CHARS:
            raise IngestError("The extracted text is too long. Upload a shorter resume.")
        if len(text) < MIN_CHARS:
            raise IngestError("Too little text could be read. Export a text PDF from your editor; scans need OCR, which this demo does not provide.")
        return text
    except IngestError:
        raise
    except Exception as exc:
        raise IngestError("That PDF could not be read. Re-export it without encryption and try again.") from exc
