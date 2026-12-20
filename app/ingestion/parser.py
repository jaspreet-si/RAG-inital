
from dataclasses import dataclass
from io import BytesIO

from pypdf import PdfReader

from app.ingestion.loader import LoadedDocument


@dataclass
class ParsedDocument:
    file_name: str
    file_path: str
    text: str


class DocumentParser:

    def parse(self, document: LoadedDocument) -> ParsedDocument:

        if document.file_type == ".txt":
            text = document.content.decode("utf-8")

        elif document.file_type == ".pdf":
            text = self._parse_pdf(document.content)

        else:
            raise ValueError(
                f"Unsupported file type: {document.file_type}"
            )

        if not text.strip():
            raise ValueError("Document contains no extractable text")

        return ParsedDocument(
            file_name=document.file_name,
            file_path=document.file_path,
            text=text
        )

    def _parse_pdf(self, content: bytes) -> str:

        pdf_file = BytesIO(content)

        reader = PdfReader(pdf_file)

        pages = []

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                pages.append(page_text)

        return "\n".join(pages)
