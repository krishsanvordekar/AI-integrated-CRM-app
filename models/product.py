from config.database import db


class product(db.Model):

    __tablename__ = "products"

    product_id = db.Column(db.Integer, primary_key=True)
    woo_product_id = db.Column(db.BigInteger, unique=True)

    product_name = db.Column(db.String(200), nullable=False)
    sku = db.Column(db.String(100))
    description = db.Column(db.Text)

    category = db.Column(db.String(100))
    product_type = db.Column(db.String(50))
    permalink = db.Column(db.String(500))
    image_url = db.Column(db.String(500))

    price = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)
    regular_price = db.Column(db.Numeric(10, 2), default=0.00)
    sale_price = db.Column(db.Numeric(10, 2), default=0.00)

    stock_quantity = db.Column(db.Integer, nullable=True)
    stock_status = db.Column(db.String(30), default="instock")
    manage_stock = db.Column(db.Boolean, default=False)