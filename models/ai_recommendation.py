
from datetime import datetime
from config.database import db


class ai_recommendation(db.Model):

    __tablename__ = "ai_recommendations"

    recommendation_id = db.Column(db.Integer, primary_key=True)

    customer_id = db.Column(
        db.Integer,
        db.ForeignKey("customers.customer_id", ondelete="CASCADE"),
        nullable=False
    )

    recommendation_type = db.Column(db.String(100))

    recommendation_text = db.Column(db.Text, nullable=False)

    reason = db.Column(db.Text)

    status = db.Column(db.String(30), default="pending")

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
