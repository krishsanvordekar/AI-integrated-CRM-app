
import os
from dotenv import load_dotenv
from flask import Flask, render_template, redirect, url_for

from config.database import db, init_db

# Controllers
from controller.auth_controller import auth_controller
from controller.dashboard_controller import dashboard_controller
from controller.customer_controller import customer_controller
from controller.order_controller import order_controller
from controller.product_controller import product_controller
from controller.ai_controller import ai_controller
from controller.integration_controller import integration_controller

# Models
from models.user import user
from models.customer import customer
from models.product import product
from models.order import order
from models.order_item import order_item
from models.customer_segment import customer_segment
from models.ai_recommendation import ai_recommendation
from models.ai_interaction import ai_interaction
from models.sync_log import sync_log

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Application configuration
app.config["SECRET_KEY"] = os.getenv(
    "SECRET_KEY",
    "commercepilot_dev_secret_change_before_deployment"
)

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False

# Initialize database
init_db(app)

# Starting route
@app.route("/")
def start():
    return redirect(url_for("auth_controller.user_login"))

# Register controllers
app.register_blueprint(auth_controller)
app.register_blueprint(dashboard_controller)
app.register_blueprint(customer_controller)
app.register_blueprint(order_controller)
app.register_blueprint(product_controller)
app.register_blueprint(ai_controller)
app.register_blueprint(integration_controller)

# Create database tables
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
