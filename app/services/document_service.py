import csv
import io

from docx import Document as DocxDocument
from fastapi import HTTPException, UploadFile, status
from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.models.business import Business
from app.models.document import Document


ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".csv"}


def extract_text(
    filename: str,
    file_bytes: bytes,
) -> str:
    filename_lower = filename.lower()

    try:
        if filename_lower.endswith(".pdf"):
            reader = PdfReader(io.BytesIO(file_bytes))

            text = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )

        elif filename_lower.endswith(".docx"):
            doc = DocxDocument(io.BytesIO(file_bytes))

            text = "\n".join(
                paragraph.text
                for paragraph in doc.paragraphs
            )

        elif filename_lower.endswith(".txt"):
            text = file_bytes.decode("utf-8")

        elif filename_lower.endswith(".csv"):
            decoded = file_bytes.decode("utf-8-sig")
            reader = csv.reader(io.StringIO(decoded))

            text = "\n".join(
                " | ".join(row)
                for row in reader
            )

        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unsupported file type",
            )

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Could not read document: {exc}",
        ) from exc

    if not text.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No readable text found in document",
        )

    return text.strip()


def save_document(
    db: Session,
    business: Business,
    upload: UploadFile,
    file_bytes: bytes,
) -> Document:
    filename = upload.filename or "unknown"

    extension = (
        "." + filename.rsplit(".", 1)[-1].lower()
        if "." in filename
        else ""
    )

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF, DOCX, TXT and CSV files are supported",
        )

    text = extract_text(
        filename=filename,
        file_bytes=file_bytes,
    )

    document = Document(
        filename=filename,
        file_type=extension,
        extracted_text=text,
        business_id=business.id,
    )

    db.add(document)

    try:
        db.commit()
        db.refresh(document)
    except Exception:
        db.rollback()
        raise

    return document


def search_documents(
    db: Session,
    business: Business,
    query: str,
    limit: int = 5,
) -> list[Document]:
    query_words = [
        word.lower()
        for word in query.split()
        if len(word) >= 3
    ]

    documents = (
        db.query(Document)
        .filter(Document.business_id == business.id)
        .all()
    )

    scored_documents = []

    for document in documents:
        text_lower = document.extracted_text.lower()

        score = sum(
            1
            for word in query_words
            if word in text_lower
        )

        if score > 0:
            scored_documents.append(
                (score, document)
            )

    scored_documents.sort(
        key=lambda item: item[0],
        reverse=True,
    )

    return [
        document
        for _, document in scored_documents[:limit]
    ]
from fastapi import HTTPException, status


def list_documents(
    db: Session,
    business: Business,
) -> list[Document]:
    return (
        db.query(Document)
        .filter(Document.business_id == business.id)
        .order_by(Document.created_at.desc())
        .all()
    )


def get_document(
    db: Session,
    business: Business,
    document_id: int,
) -> Document:
    document = (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.business_id == business.id,
        )
        .first()
    )

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    return document


def delete_document(
    db: Session,
    business: Business,
    document_id: int,
) -> None:
    document = get_document(
        db=db,
        business=business,
        document_id=document_id,
    )

    db.delete(document)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise