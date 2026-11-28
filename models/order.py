from config.database import db


class order(db.Model):

    __tablename__ = "orders"

    order_id = db.Column(db.Integer, primary_key=True)

    woo_order_id = db.Column(db.BigInteger, unique=True)

    customer_id = db.Column(
        db.Integer,
        db.ForeignKey("customers.customer_id", ondelete="SET NULL"),
        nullable=True
    )

    order_date = db.Column(db.DateTime)

    total_amount = db.Column(
        db.Numeric(12, 2),
        nullable=False,
        default=0.00
    )

    payment_status = db.Column(db.String(50))

    order_status = db.Column(db.String(50))

    # Customer relationship
    customer = db.relationship(
        "customer",
        back_populates="orders"
    )

    # Order items relationship
    items = db.relationship(
        "order_item",
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="select"
    )