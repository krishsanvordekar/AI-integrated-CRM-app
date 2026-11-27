
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash
)

from utils.auth_decorator import login_required
from service.order_service import OrderService

order_controller = Blueprint("order_controller", __name__)

order_service = OrderService()


@order_controller.route("/orders")
@login_required
def get_orders():

    try:
        keyword = request.args.get("search", "").strip()
        status = request.args.get("status", "").strip()

        orders = order_service.get_orders(keyword, status)

        return render_template(
            "orders/orders.html",
            orders=orders,
            search=keyword,
            selected_status=status
        )

    except Exception as e:
        flash(str(e), "danger")

        return render_template(
            "orders/orders.html",
            orders=[],
            search="",
            selected_status=""
        )


@order_controller.route("/orders/<int:order_id>")
@login_required
def order_details(order_id):

    try:
        order = order_service.get_order_details(order_id)

        if not order:
            flash("Order not found.", "danger")
            return redirect(
                url_for("order_controller.get_orders")
            )

        return render_template(
            "orders/order_details.html",
            order=order
        )

    except Exception as e:
        flash(str(e), "danger")
        return redirect(
            url_for("order_controller.get_orders")
        )
