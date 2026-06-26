from fastapi import FastAPI, Depends, Query
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Product
from app.schemas import ProductResponse, ProductListResponse


Base.metadata.create_all(bind=engine)

app = FastAPI()   # ✅ MUST BE BEFORE ANY @app.route


@app.get("/")
def root():
    return {"message": "Backend is running successfully!"}

from sqlalchemy import or_

@app.get("/products", response_model=ProductListResponse)
def get_products(
    category: str | None = Query(default=None),
    q: str | None = Query(default=None),
    limit: int = Query(default=20, le=100),
    cursor: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(Product)

    # Filter by category
    if category:
        query = query.filter(Product.category == category)

    # Search feature
    if q:
        query = query.filter(
            or_(
                Product.name.ilike(f"%{q}%"),
                Product.category.ilike(f"%{q}%")
            )
        )

    # Cursor pagination
    if cursor:
        cursor_id = int(cursor)
        query = query.filter(Product.id < cursor_id)

    products = (
        query.order_by(Product.id.desc())
        .limit(limit)
        .all()
    )

    next_cursor = str(products[-1].id) if products else None

    return {
        "items": products,
        "next_cursor": next_cursor
    }