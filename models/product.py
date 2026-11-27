
from datetime import datetime
from config.database import db


class product(db.Model):

    __tablename__ = "products"

    product_id = db.Column(db.Integer, primary_key=True)

    woo_product_id = db.Column(db.BigInteger, unique=True)

    product_name = db.Column(db.String(200), nullable=False)

    category = db.Column(db.String(100))

    price = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)

    stock_quantity = db.Column(db.Integer, default=0)

    stock_status = db.Column(db.String(30), default="instock")
