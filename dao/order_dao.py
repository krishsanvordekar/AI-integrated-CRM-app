from sqlalchemy import or_, func

from config.database import db
from models.order import order
from models.order_item import order_item
from models.product import product


# WooCommerce "processing" means payment has been received and the order
# is awaiting fulfilment. "completed" and locally stored "paid" also count.
PAID_STATUSES = ("paid", "processing", "completed")


class OrderDAO:
    def get_all(self):
        return order.query.order_by(order.order_date.desc()).all()

    def get_by_id(self, order_id):
        return db.session.get(order, order_id)

    def get_by_woocommerce_id(self, woo_order_id):
        return order.query.filter_by(woo_order_id=woo_order_id).first()

    def get_orders(self, keyword="", status=""):
        query = order.query
        if keyword:
            search = f"%{keyword}%"
            query = query.filter(or_(
                order.woo_order_id.cast(db.String).ilike(search),
                order.payment_status.ilike(search),
                order.order_status.ilike(search)
            ))
        if status:
            query = query.filter(order.order_status == status)
        return query.order_by(order.order_date.desc()).all()

    def get_total_count(self):
        return order.query.count()

    def get_recent_orders(self, limit=5):
        return order.query.order_by(order.order_date.desc()).limit(limit).all()

    def get_orders_by_customer(self, customer_id):
        return order.query.filter_by(customer_id=customer_id).order_by(
            order.order_date.desc()
        ).all()

    def get_order_items(self, order_id):
        return order_item.query.filter_by(order_id=order_id).all()

    def get_paid_orders(self):
        return order.query.filter(
            func.lower(order.payment_status).in_(PAID_STATUSES)
        ).all()

    def get_paid_orders_since(self, start_date):
        return order.query.filter(
            func.lower(order.payment_status).in_(PAID_STATUSES),
            order.order_date >= start_date
        ).all()

    def upsert_woocommerce_order(self, data, line_items):
        try:
            existing = self.get_by_woocommerce_id(data["woo_order_id"])

            if existing:
                for key, value in data.items():
                    if hasattr(existing, key):
                        setattr(existing, key, value)
                db.session.flush()
                order_id = existing.order_id
                order_item.query.filter_by(order_id=order_id).delete(
                    synchronize_session=False
                )
            else:
                existing = order(**data)
                db.session.add(existing)
                db.session.flush()
                order_id = existing.order_id

            for item in line_items:
                woo_product_id = item.get("product_id")
                local_product = (
                    product.query.filter_by(woo_product_id=woo_product_id).first()
                    if woo_product_id else None
                )
                new_item = order_item(
                    order_id=order_id,
                    product_id=local_product.product_id if local_product else None,
                    quantity=int(item.get("quantity") or 0),
                    unit_price=float(item.get("price") or 0),
                    subtotal=float(item.get("subtotal") or 0)
                )
                db.session.add(new_item)

            db.session.commit()
            return order_id
        except Exception:
            db.session.rollback()
            raise
