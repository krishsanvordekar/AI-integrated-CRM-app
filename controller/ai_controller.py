
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash
)

from utils.auth_decorator import login_required
from service.ai_service import AIService
from service.customer_service import CustomerService


ai_controller = Blueprint("ai_controller", __name__)

ai_service = AIService()
customer_service = CustomerService()


@ai_controller.route("/ai-assistant", methods=["GET", "POST"])
@login_required
def ai_assistant():

    response = None

    interaction_history = ai_service.get_interaction_history()

    if request.method == "POST":

        query = request.form.get("query", "").strip()

        if not query:
            flash("Please enter a question.", "warning")
        else:
            response = ai_service.ask_assistant(query)

            if response.startswith("Gemini API quota"):
                flash(response, "warning")

            interaction_history = ai_service.get_interaction_history()

    return render_template(
        "ai/ai_assistant.html",
        response=response,
        interaction_history=interaction_history
    )


@ai_controller.route(
    "/ai/customer-analysis/<int:customer_id>",
    methods=["GET", "POST"]
)
@login_required
def customer_analysis(customer_id):

    customer = customer_service.get_customer_details(customer_id)

    if not customer:
        flash("Customer not found.", "danger")
        return redirect(url_for("customer_controller.get_customers"))

    analysis = None

    if request.method == "POST":

        analysis = ai_service.analyze_customer(customer_id)

        if analysis.startswith("Gemini API quota"):
            flash(analysis, "warning")

    return render_template(
        "ai/customer_analysis.html",
        customer=customer,
        analysis=analysis
    )


@ai_controller.route(
    "/ai/generate-message/<int:customer_id>",
    methods=["POST"]
)
@login_required
def generate_marketing_message(customer_id):

    customer = customer_service.get_customer_details(customer_id)

    if not customer:
        flash("Customer not found.", "danger")
        return redirect(url_for("customer_controller.get_customers"))

    message = ai_service.generate_marketing_message(customer_id)

    if message.startswith("Gemini API quota"):
        flash(message, "warning")

    return render_template(
        "ai/marketing_message.html",
        customer=customer,
        message=message
    )


@ai_controller.route("/ai/insights", methods=["GET", "POST"])
@login_required
def business_insights():

    insights = None

    if request.method == "POST":

        insights = ai_service.get_business_insights()

        if insights.startswith("Gemini API quota"):
            flash(insights, "warning")

    return render_template(
        "ai/business_insights.html",
        insights=insights
    )
