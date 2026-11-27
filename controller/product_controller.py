
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash
)

from utils.auth_decorator import login_required
from service.product_service import ProductService

product_controller = Blueprint(
    "product_controller", __name__
)

product_service = ProductService()


@product_controller.route("/products")
@login_required
def get_products():

    try:
        keyword = request.args.get("search", "").strip()
        stock_status = request.args.get("stock", "").strip()

        products = product_service.get_products(
            keyword, stock_status
        )

        return render_template(
            "products/products.html",
            products=products,
            search=keyword,
            selected_stock=stock_status
        )

    except Exception as e:
        flash(str(e), "danger")

        return render_template(
            "products/products.html",
            products=[],
            search="",
            selected_stock=""
        )


@product_controller.route("/products/<int:product_id>")
@login_required
def product_details(product_id):

    try:
        product = product_service.get_product_by_id(
            product_id
        )

        if not product:
            flash("Product not found.", "danger")
            return redirect(
                url_for("product_controller.get_products")
            )

        return render_template(
            "products/product_details.html",
            product=product
        )

    except Exception as e:
        flash(str(e), "danger")
        return redirect(
            url_for("product_controller.get_products")
        )
