
from datetime import datetime
from config.database import db


class customer_segment(db.Model):

    __tablename__ = "customer_segments"

    segment_id = db.Column(db.Integer, primary_key=True)

    customer_id = db.Column(
        db.Integer,
        db.ForeignKey("customers.customer_id", ondelete="CASCADE"),
        nullable=False
    )

    segment_name = db.Column(db.String(50), nullable=False)

    recency_score = db.Column(db.Integer, default=0)

    frequency_score = db.Column(db.Integer, default=0)

    monetary_score = db.Column(db.Numeric(12, 2), default=0.00)

    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)
