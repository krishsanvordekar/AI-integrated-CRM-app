
from functools import wraps
from flask import session, redirect, url_for, flash


def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if not session.get("user_id"):
            flash("Please login to continue.", "warning")
            return redirect(url_for("auth_controller.user_login"))

        return function(*args, **kwargs)

    return wrapper
