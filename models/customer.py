from datetime import datetime
from config.database import db


class customer(db.Model):
    __tablename__ = "customers"

    customer_id = db.Column(db.Integer, primary_key=True)
    woo_customer_id = db.Column(db.BigInteger, unique=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100))
    email = db.Column(db.String(150), unique=True)
    phone = db.Column(db.String(20))
    city = db.Column(db.String(100))
    total_orders = db.Column(db.Integer, default=0)
    total_spending = db.Column(db.Numeric(12, 2), default=0.00)
    last_purchase_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    address = db.Column(db.String(255))
    address_2 = db.Column(db.String(255))
    state = db.Column(db.String(100))
    postcode = db.Column(db.String(20))
    country = db.Column(db.String(100))
    company = db.Column(db.String(150))

    # Enables customer.orders and the matching order.customer relationship.
    orders = db.relationship("order", back_populates="customer", lazy="select")
