
from werkzeug.security import generate_password_hash, check_password_hash

from dao.user_dao import UserDAO


class UserService:

    def __init__(self):
        self.user_dao = UserDAO()

    def authenticate_user(self, email, password):

        user = self.user_dao.get_by_email(email)

        if not user:
            return None

        if not check_password_hash(user.password_hash, password):
            return None

        if not user.is_active:
            return None

        return user

    def create_user(self, data):

        email = data.get("email", "").strip().lower()
        password = data.get("password", "")
        full_name = data.get("full_name", "").strip()
        role = data.get("role", "ADMIN")

        if not full_name or not email or not password:
            raise ValueError("All required fields must be provided.")

        if len(password) < 8:
            raise ValueError("Password must contain at least 8 characters.")

        if role not in ["ADMIN", "STAFF"]:
            raise ValueError("Invalid user role.")

        if self.user_dao.get_by_email(email):
            raise ValueError("Email already registered.")

        password_hash = generate_password_hash(password)

        user_data = {
            "full_name": full_name,
            "email": email,
            "password_hash": password_hash,
            "role": role
        }

        return self.user_dao.insert_user(user_data)

    def get_user_by_id(self, user_id):
        return self.user_dao.get_by_id(user_id)
