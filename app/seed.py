from faker import Faker
import random
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine
from app.models import Base, Product

fake = Faker()

# Create the products table if it doesn't exist
Base.metadata.create_all(bind=engine)

categories = [
    "Electronics",
    "Clothing",
    "Books",
    "Home",
    "Sports",
    "Beauty",
    "Toys",
]


def seed_products(total=200000, batch_size=5000):
    db: Session = SessionLocal()

    try:
        for start in range(0, total, batch_size):
            products = []

            for _ in range(batch_size):
                products.append(
                    Product(
                        name=fake.word().title(),
                        category=random.choice(categories),
                        price=round(random.uniform(100, 5000), 2),
                    )
                )

            db.bulk_save_objects(products)
            db.commit()

            print(f"Inserted {start + batch_size} products")

    finally:
        db.close()


if __name__ == "__main__":
    seed_products()