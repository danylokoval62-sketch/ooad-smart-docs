"""Factory: choose the Document class by file extension. New formats are registered, not hard-coded."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from smart_docs.document import Document, ImageDocument, TextDocument
from smart_docs.ocr import OcrEngine, TesseractAdapter

Creator = Callable[[Path], Document]


class DocumentFactory:
    """.txt/.md -> TextDocument; .png/.jpg/.jpeg/.tif/.tiff -> ImageDocument with the factory's OCR
    (TesseractAdapter if none is given); anything else -> ValueError.

    A registry (extension -> creator) replaces an if/elif chain: open for extension, closed for modification.
    """

    def __init__(self, ocr: OcrEngine | None = None):
        self.ocr = ocr or TesseractAdapter()
        self._creators: dict[str, Creator] = {}
        for ext in (".txt", ".md"):
            self.register(ext, TextDocument)
        for ext in (".png", ".jpg", ".jpeg", ".tif", ".tiff"):
            self.register(ext, lambda path: ImageDocument(path, self.ocr))

    def register(self, extension: str, creator: Creator) -> None:
        self._creators[extension.lower()] = creator

    def create(self, path: str | Path) -> Document:
        path = Path(path)
        creator = self._creators.get(path.suffix.lower())
        if creator is None:
            raise ValueError(f"unsupported file type: {path.suffix!r}")
        return creator(path)
