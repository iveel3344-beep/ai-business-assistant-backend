from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.business import Business
from app.models.product import Product
from app.schemas.product import (
    ProductCreate,
    ProductUpdate,
)


def create_product(
    db: Session,
    business: Business,
    product_data: ProductCreate,
) -> Product:
    product = Product(
        name=product_data.name,
        description=product_data.description,
        price=product_data.price,
        stock=product_data.stock,
        category=product_data.category,
        business_id=business.id,
    )

    db.add(product)

    try:
        db.commit()
        db.refresh(product)
    except Exception:
        db.rollback()
        raise

    return product


def list_products(
    db: Session,
    business: Business,
) -> list[Product]:
    return (
        db.query(Product)
        .filter(
            Product.business_id == business.id
        )
        .order_by(
            Product.created_at.desc()
        )
        .all()
    )


def get_product(
    db: Session,
    business: Business,
    product_id: int,
) -> Product:
    product = (
        db.query(Product)
        .filter(
            Product.id == product_id,
            Product.business_id == business.id,
        )
        .first()
    )

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    return product


def update_product(
    db: Session,
    business: Business,
    product_id: int,
    product_data: ProductUpdate,
) -> Product:
    product = get_product(
        db=db,
        business=business,
        product_id=product_id,
    )

    update_data = product_data.model_dump(
        exclude_unset=True
    )

    for field, value in update_data.items():
        setattr(
            product,
            field,
            value,
        )

    try:
        db.commit()
        db.refresh(product)
    except Exception:
        db.rollback()
        raise

    return product


def delete_product(
    db: Session,
    business: Business,
    product_id: int,
) -> None:
    product = get_product(
        db=db,
        business=business,
        product_id=product_id,
    )

    db.delete(product)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise


def search_products(
    db: Session,
    business: Business,
    query: str,
    limit: int = 5,
) -> list[Product]:
    products = (
        db.query(Product)
        .filter(
            Product.business_id == business.id
        )
        .all()
    )

    query_words = [
        word.lower().strip(".,!?")
        for word in query.split()
        if len(word.strip(".,!?")) >= 2
    ]

    scored_products = []

    for product in products:
        searchable_text = (
            f"{product.name} "
            f"{product.description or ''} "
            f"{product.category or ''}"
        ).lower()

        score = sum(
            1
            for word in query_words
            if word in searchable_text
        )

        if score > 0:
            scored_products.append(
                (score, product)
            )

    scored_products.sort(
        key=lambda item: item[0],
        reverse=True,
    )

    return [
        product
        for _, product in scored_products[:limit]
    ]