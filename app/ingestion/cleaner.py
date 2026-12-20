
import re
from dataclasses import dataclass

from app.ingestion.parser import ParsedDocument


@dataclass
class CleanedDocument:
    file_name: str
    file_path: str
    text: str


class DocumentCleaner:

    def clean(self, document: ParsedDocument) -> CleanedDocument:

        text = document.text

        # 1. Normalize line endings
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        # 2. Remove unwanted control characters
        text = re.sub(
            r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]",
            "",
            text
        )

        # 3. Remove extra spaces and tabs
        text = re.sub(r"[ \t]+", " ", text)

        # 4. Remove excessive blank lines
        text = re.sub(r"\n{3,}", "\n\n", text)

        # 5. Remove leading and trailing whitespace
        text = text.strip()

        return CleanedDocument(
            file_name=document.file_name,
            file_path=document.file_path,
            text=text
        )
