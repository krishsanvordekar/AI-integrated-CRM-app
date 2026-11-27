
from flask import (
    Blueprint, render_template, redirect,
    url_for, flash, request
)

from utils.auth_decorator import login_required
from service.woocommerce_service import WooCommerceService

integration_controller = Blueprint(
    "integration_controller", __name__
)

woocommerce_service = WooCommerceService()


@integration_controller.route("/integration")
@login_required
def integration_page():

    try:
        connection_status = (
            woocommerce_service.get_connection_status()
        )

        sync_history = (
            woocommerce_service.get_sync_history()
        )

        return render_template(
            "integration/integration.html",
            connection_status=connection_status,
            sync_history=sync_history
        )

    except Exception as e:
        flash(str(e), "danger")

        return render_template(
            "integration/integration.html",
            connection_status=False,
            sync_history=[]
        )


@integration_controller.route(
    "/integration/test",
    methods=["POST"]
)
@login_required
def test_connection():

    try:
        result = woocommerce_service.test_connection()

        if result:
            flash("WooCommerce connected successfully!", "success")
        else:
            flash("Unable to connect to WooCommerce.", "danger")

    except Exception as e:
        flash(str(e), "danger")

    return redirect(
        url_for("integration_controller.integration_page")
    )


@integration_controller.route(
    "/integration/sync/<string:sync_type>",
    methods=["POST"]
)
@login_required
def sync_data(sync_type):

    allowed_types = ["customers", "orders", "products"]

    if sync_type not in allowed_types:
        flash("Invalid synchronization type.", "danger")
        return redirect(
            url_for("integration_controller.integration_page")
        )

    try:
        result = woocommerce_service.sync_data(sync_type)

        if result:
            flash(
                f"{sync_type.capitalize()} synchronized successfully!",
                "success"
            )
        else:
            flash(
                f"Unable to synchronize {sync_type}.",
                "danger"
            )

    except Exception as e:
        flash(str(e), "danger")

    return redirect(
        url_for("integration_controller.integration_page")
    )


@integration_controller.route(
    "/integration/sync-all",
    methods=["POST"]
)
@login_required
def sync_all():

    try:
        result = woocommerce_service.sync_all()

        if result:
            flash("All WooCommerce data synchronized successfully!", "success")
        else:
            flash("Synchronization failed.", "danger")

    except Exception as e:
        flash(str(e), "danger")

    return redirect(
        url_for("integration_controller.integration_page")
    )
