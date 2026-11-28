from sqlalchemy import or_

from config.database import db
from models.product import product


class ProductDAO:

    def get_all(self):
        return product.query.order_by(
            product.product_id.desc()
        ).all()

    def get_by_id(self, product_id):
        return db.session.get(product, product_id)

    def get_by_woocommerce_id(self, woo_product_id):
        return product.query.filter_by(
            woo_product_id=woo_product_id
        ).first()

    def get_products(self, keyword="", stock_status=""):

        query = product.query

        if keyword:
            search = f"%{keyword}%"

            query = query.filter(
                or_(
                    product.product_name.ilike(search),
                    product.sku.ilike(search),
                    product.category.ilike(search)
                )
            )

        if stock_status == "low":
            query = query.filter(
                product.manage_stock.is_(True),
                product.stock_quantity.isnot(None),
                product.stock_quantity > 0,
                product.stock_quantity <= 5
            )

        elif stock_status:
            query = query.filter(
                product.stock_status == stock_status
            )

        return query.order_by(
            product.product_id.desc()
        ).all()

    def get_total_count(self):
        return product.query.count()

    def get_low_stock_products(self, threshold=5):
        return product.query.filter(
            product.manage_stock.is_(True),
            product.stock_quantity.isnot(None),
            product.stock_quantity <= threshold,
            product.stock_quantity > 0
        ).all()

    def get_out_of_stock_products(self):
        return product.query.filter(
            product.stock_status == "outofstock"
        ).all()

    def upsert_woocommerce_product(self, data):

        try:
            existing = self.get_by_woocommerce_id(
                data["woo_product_id"]
            )

            if existing:
                for key, value in data.items():
                    if hasattr(existing, key):
                        setattr(existing, key, value)
            else:
                existing = product(**data)
                db.session.add(existing)

            db.session.commit()

            return existing.product_id

        except Exception:
            db.session.rollback()
            raise