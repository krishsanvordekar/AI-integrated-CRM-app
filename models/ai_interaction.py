
from datetime import datetime
from config.database import db


class ai_interaction(db.Model):

    __tablename__ = "ai_interactions"

    interaction_id = db.Column(db.Integer, primary_key=True)

    customer_id = db.Column(
        db.Integer,
        db.ForeignKey("customers.customer_id", ondelete="SET NULL"),
        nullable=True
    )

    user_query = db.Column(db.Text, nullable=False)

    ai_response = db.Column(db.Text)

    model_name = db.Column(db.String(100))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
