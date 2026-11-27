
from config.database import db
from models.ai_recommendation import ai_recommendation


class RecommendationDAO:

    def get_all(self):

        return ai_recommendation.query.order_by(
            ai_recommendation.created_at.desc()
        ).all()

    def get_by_id(self, recommendation_id):

        return db.session.get(
            ai_recommendation,
            recommendation_id
        )

    def get_by_customer(self, customer_id):

        return ai_recommendation.query.filter_by(
            customer_id=customer_id
        ).order_by(
            ai_recommendation.created_at.desc()
        ).all()

    def insert_recommendation(self, data):

        try:
            recommendation = ai_recommendation(
                customer_id=data.get("customer_id"),
                recommendation_type=data["recommendation_type"],
                recommendation_text=data["recommendation_text"],
                reason=data.get("reason"),
                status=data.get("status", "PENDING")
            )

            db.session.add(recommendation)
            db.session.commit()

            return recommendation.recommendation_id

        except Exception:
            db.session.rollback()
            raise

    def update_status(self, recommendation_id, status):

        try:
            recommendation = self.get_by_id(recommendation_id)

            if not recommendation:
                return False

            recommendation.status = status

            db.session.commit()

            return True

        except Exception:
            db.session.rollback()
            raise
