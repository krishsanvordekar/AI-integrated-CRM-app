
from flask import (
    Blueprint, request, render_template,
    redirect, flash, url_for, session
)

from service.user_service import UserService

auth_controller = Blueprint("auth_controller", __name__)

user_service = UserService()


@auth_controller.route("/login", methods=["GET", "POST"])
def user_login():

    if session.get("user_id"):
        return redirect(url_for("dashboard_controller.dashboard"))

    if request.method == "GET":
        return render_template("login.html")

    try:
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter email and password.", "danger")
            return render_template("login.html")

        user = user_service.authenticate_user(email, password)

        if not user:
            flash("Invalid email or password.", "danger")
            return render_template("login.html")

        if not user.is_active:
            flash("Your account is inactive.", "danger")
            return render_template("login.html")

        session.clear()
        session["user_id"] = user.user_id
        session["user_name"] = user.full_name
        session["user_email"] = user.email
        session["role"] = user.role

        session.permanent = True

        flash("Welcome to CommercePilot AI!", "success")

        return redirect(url_for("dashboard_controller.dashboard"))

    except Exception as e:
        print("LOGIN ERROR:", str(e))
        flash("Unable to login. Please try again.", "danger")
        return render_template("login.html")


@auth_controller.route("/logout")
def user_logout():

    session.clear()

    flash("You have been logged out successfully.", "success")

    return redirect(url_for("auth_controller.user_login"))
