
from config.database import db
from models.ai_interaction import ai_interaction


class AIInteractionDAO:

    def insert_interaction(
        self,
        query,
        response,
        model_name,
        customer_id=None
    ):

        try:
            interaction = ai_interaction(
                customer_id=customer_id,
                user_query=query,
                ai_response=response,
                model_name=model_name
            )

            db.session.add(interaction)
            db.session.commit()

            return interaction.interaction_id

        except Exception:
            db.session.rollback()
            raise

    def get_all(self):

        return ai_interaction.query.order_by(
            ai_interaction.created_at.desc()
        ).all()

    def get_by_customer(self, customer_id):

        return ai_interaction.query.filter_by(
            customer_id=customer_id
        ).order_by(
            ai_interaction.created_at.desc()
        ).all()
