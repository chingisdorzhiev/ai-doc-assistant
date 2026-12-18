from pydantic import BaseModel


class ExtractedPage(BaseModel):
    number: int
    text: str


class ExtractedDocument(BaseModel):
    filename: str
    pages: list[ExtractedPage]
