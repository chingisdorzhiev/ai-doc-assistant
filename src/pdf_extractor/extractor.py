import json
from pathlib import Path

import pymupdf
from pymupdf import FileDataError
from pymupdf import FileNotFoundError as PyMuPDFFileNotFoundError

from pdf_extractor.models import ExtractedDocument, ExtractedPage


def extract_pdf(pdf_path: str | Path) -> ExtractedDocument:
    filename = Path(pdf_path).name
    pages: list[ExtractedPage] = []

    with pymupdf.open(pdf_path) as pdf_doc:
        for index, pdf_page in enumerate(pdf_doc):
            text = pdf_page.get_text()
            if text.strip() != "":
                extracted_page = ExtractedPage(
                    number=index + 1,
                    text=text,
                )
                pages.append(extracted_page)

    return ExtractedDocument(filename=filename, pages=pages)


def extract_directory(input_path: str | Path) -> list[ExtractedDocument]:
    extracted_documents: list[ExtractedDocument] = []
    input_dir = Path(input_path)

    if not input_dir.exists():
        raise FileNotFoundError(f"Directory not found: {input_dir}")

    if not input_dir.is_dir():
        raise NotADirectoryError(f"Not a directory: {input_dir}")

    for file_path in input_dir.glob("*.pdf"):
        if file_path.is_file():
            try:
                extracted_document = extract_pdf(file_path)
            except (PyMuPDFFileNotFoundError, FileDataError) as error:
                print(f"filename: {file_path.name}")
                print(f"error: {error}")
            else:
                extracted_documents.append(extracted_document)
                save_document(extracted_document, "output")

    return extracted_documents


def save_document(
    extracted_document: ExtractedDocument, output_path: str | Path
) -> None:
    output_dir = Path(output_path)
    output_dir.mkdir(parents=True, exist_ok=True)

    json_filename = Path(extracted_document.filename).stem + ".json"
    document_dict = extracted_document.model_dump()

    with open(output_dir / json_filename, "w", encoding="utf-8") as file:
        json.dump(document_dict, file, ensure_ascii=False, indent=2)
