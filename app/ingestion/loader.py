from pathlib import Path
from dataclasses import dataclass

@dataclass
class LoadedDocument:
    file_name:str
    file_path:str
    file_type:str
    content:bytes


class DocumentLoader:

    SUPPORTED_EXTENSIONS = {".pdf", ".txt"}

    def load(self,file_path:str) -> LoadedDocument:
        path = Path(file_path)


        if not path.exists():
            raise FileNotFoundError(
                f'file not found : {file_path}'
            )

        if path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file type: {path.suffix}"
            )


        # 3. Read file content
        content = path.read_bytes()

        return LoadedDocument(
            file_name=path.name,
            file_path=str(path),
            file_type=path.suffix.lower(),
            content=content
        )