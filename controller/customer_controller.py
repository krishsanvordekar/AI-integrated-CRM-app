
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash
)

from utils.auth_decorator import login_required
from service.customer_service import CustomerService

customer_controller = Blueprint(
    "customer_controller", __name__
)

customer_service = CustomerService()


@customer_controller.route("/customers")
@login_required
def get_customers():

    try:
        keyword = request.args.get("search", "").strip()
        segment = request.args.get("segment", "").strip()

        customers = customer_service.get_customers(
            keyword, segment
        )

        return render_template(
            "customers/customers.html",
            customers=customers,
            search=keyword,
            selected_segment=segment
        )

    except Exception as e:
        flash(str(e), "danger")
        return render_template(
            "customers/customers.html",
            customers=[],
            search="",
            selected_segment=""
        )


@customer_controller.route("/customers/<int:customer_id>")
@login_required
def customer_details(customer_id):

    try:
        customer = customer_service.get_customer_details(
            customer_id
        )

        if not customer:
            flash("Customer not found.", "danger")
            return redirect(
                url_for("customer_controller.get_customers")
            )

        return render_template(
            "customers/customer_details.html",
            customer=customer
        )

    except Exception as e:
        flash(str(e), "danger")
        return redirect(
            url_for("customer_controller.get_customers")
        )


@customer_controller.route("/customers/segment/<segment_name>")
@login_required
def filter_customers_by_segment(segment_name):

    try:
        customers = customer_service.get_customers_by_segment(
            segment_name
        )

        return render_template(
            "customers/customers.html",
            customers=customers,
            search="",
            selected_segment=segment_name
        )

    except Exception as e:
        flash(str(e), "danger")
        return redirect(
            url_for("customer_controller.get_customers")
        )
