
from config.database import db
from models.user import user


class UserDAO:

    def get_by_email(self, email):
        return user.query.filter_by(email=email).first()

    def get_by_id(self, user_id):
        return db.session.get(user, user_id)

    def insert_user(self, data):

        try:
            new_user = user(
                full_name=data["full_name"],
                email=data["email"],
                password_hash=data["password_hash"],
                role=data.get("role", "ADMIN"),
                is_active=True
            )

            db.session.add(new_user)
            db.session.commit()

            return new_user.user_id

        except Exception:
            db.session.rollback()
            raise

    def get_all(self):
        return user.query.order_by(user.created_at.desc()).all()
