
from app import app
from config.database import db
from models.user import user
from werkzeug.security import generate_password_hash

with app.app_context():

    # Check whether admin already exists
    existing_admin = user.query.filter_by(
        email="admin@commercepilot.com"
    ).first()

    if existing_admin:
        print("Admin user already exists!")

    else:
        admin = user(
            full_name="CommercePilot Admin",
            email="admin@crm.com",
            password_hash=generate_password_hash("Admin@123"),
            role="admin",
            is_active=True
        )

        db.session.add(admin)
        db.session.commit()

        print("Admin user created successfully!")
