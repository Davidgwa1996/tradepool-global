"""Only generic product taxonomy is seeded; never seed fictional live pools."""
from sqlalchemy import select
from sqlalchemy.orm import Session
from .catalogue import CATEGORIES, DEFAULT_SPECS, slugify
from .models import Category, Product

def seed_catalogue(db: Session):
    if db.scalar(select(Category.id).limit(1)) is None:
        for idx, (name, icon, regulated, unit, products) in enumerate(CATEGORIES):
            item = Category(name=name,slug=slugify(name),icon=icon,
                description=f'Structured {name.lower()} sourcing and specifications.',regulated=regulated,sort_order=idx)
            for product_name in products:
                item.products.append(Product(slug=slugify(product_name),name=product_name,unit=unit,specifications=DEFAULT_SPECS.copy()))
            db.add(item)
        db.commit()
