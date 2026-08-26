from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.core.auth import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.product import (
    ProductCreate,
    ProductResponse,
    ProductUpdate,
)
from app.services.business_service import get_my_business
from app.services.product_service import (
    create_product,
    delete_product,
    get_product,
    list_products,
    update_product,
)


router = APIRouter(
    prefix="/products",
    tags=["Products"],
)


@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_product_endpoint(
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(db, current_user)

    return create_product(
        db=db,
        business=business,
        product_data=product_data,
    )


@router.get(
    "",
    response_model=list[ProductResponse],
)
def list_products_endpoint(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(db, current_user)

    return list_products(
        db=db,
        business=business,
    )


@router.get(
    "/{product_id}",
    response_model=ProductResponse,
)
def get_product_endpoint(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(db, current_user)

    return get_product(
        db=db,
        business=business,
        product_id=product_id,
    )


@router.put(
    "/{product_id}",
    response_model=ProductResponse,
)
def update_product_endpoint(
    product_id: int,
    product_data: ProductUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(db, current_user)

    return update_product(
        db=db,
        business=business,
        product_id=product_id,
        product_data=product_data,
    )


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_product_endpoint(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    business = get_my_business(db, current_user)

    delete_product(
        db=db,
        business=business,
        product_id=product_id,
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)