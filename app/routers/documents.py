from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.document import DocumentResponse
from app.services.business_service import get_my_business
from app.services.document_service import (
    delete_document,
    get_document,
    list_documents,
    save_document,
    search_documents,
)


router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)


@router.post(
    "/upload",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(
        db=db,
        current_user=current_user,
    )

    file_bytes = await file.read()

    # Maximum file size: 10 MB
    if len(file_bytes) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File is too large. Maximum size is 10 MB.",
        )

    return save_document(
        db=db,
        business=business,
        upload=file,
        file_bytes=file_bytes,
    )


@router.get(
    "/search",
    response_model=list[DocumentResponse],
)
def search_uploaded_documents(
    q: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(
        db=db,
        current_user=current_user,
    )

    return search_documents(
        db=db,
        business=business,
        query=q,
    )


@router.get(
    "",
    response_model=list[DocumentResponse],
)
def read_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(
        db=db,
        current_user=current_user,
    )

    return list_documents(
        db=db,
        business=business,
    )


@router.get(
    "/{document_id}",
    response_model=DocumentResponse,
)
def read_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(
        db=db,
        current_user=current_user,
    )

    return get_document(
        db=db,
        business=business,
        document_id=document_id,
    )


@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(
        db=db,
        current_user=current_user,
    )

    delete_document(
        db=db,
        business=business,
        document_id=document_id,
    )

    return None