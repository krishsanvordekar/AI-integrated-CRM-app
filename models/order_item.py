from config.database import db


class order_item(db.Model):

    __tablename__ = "order_items"

    item_id = db.Column(
        db.Integer,
        primary_key=True
    )

    order_id = db.Column(
        db.Integer,
        db.ForeignKey("orders.order_id", ondelete="CASCADE"),
        nullable=False
    )

    product_id = db.Column(
        db.Integer,
        db.ForeignKey("products.product_id", ondelete="SET NULL"),
        nullable=True
    )

    quantity = db.Column(
        db.Integer,
        nullable=False,
        default=1
    )

    unit_price = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0.00
    )

    subtotal = db.Column(
        db.Numeric(12, 2),
        nullable=False,
        default=0.00
    )

    order = db.relationship(
        "order",
        back_populates="items"
    )

    product = db.relationship("product")