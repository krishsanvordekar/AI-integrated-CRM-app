from flask import Blueprint, render_template, redirect, url_for, session

from utils.auth_decorator import login_required
from service.analytics_service import AnalyticsService
from service.order_service import OrderService
from service.ai_service import AIService


dashboard_controller = Blueprint(
    "dashboard_controller", __name__
)

analytics_service = AnalyticsService()
order_service = OrderService()
ai_service = AIService()


@dashboard_controller.route("/")
@dashboard_controller.route("/dashboard")
@login_required
def dashboard():
    """Render dashboard using database analytics only; do not call Gemini here."""
    try:
        stats = analytics_service.get_dashboard_stats()
        revenue_chart = analytics_service.generate_revenue_chart()
        segment_chart = analytics_service.generate_segment_chart()
        recent_orders = order_service.get_recent_orders(5)
        top_customers = analytics_service.get_top_customers(5)

        # Reuse the last insight saved in this user's Flask session.
        # Refreshing the dashboard will not make another Gemini API request.
        business_insight = session.get(
            "business_insight",
            "Generate an AI insight when you need one."
        )

        return render_template(
            "dashboard.html",
            stats=stats,
            revenue_chart=revenue_chart,
            segment_chart=segment_chart,
            recent_orders=recent_orders,
            top_customers=top_customers,
            business_insight=business_insight
        )

    except Exception as error:
        print("DASHBOARD ERROR:", str(error))

        return render_template(
            "dashboard.html",
            stats={},
            revenue_chart=None,
            segment_chart=None,
            recent_orders=[],
            top_customers=[],
            business_insight=session.get(
                "business_insight",
                "AI insights are available on demand."
            )
        )


@dashboard_controller.route("/dashboard/generate-insight", methods=["POST"])
@login_required
def generate_dashboard_insight():
    """Generate one Gemini insight only when the user explicitly requests it."""
    try:
        insight = ai_service.get_dashboard_insight()
        session["business_insight"] = insight

    except Exception as error:
        print("DASHBOARD AI INSIGHT ERROR:", str(error))
        session["business_insight"] = (
            "AI insights are temporarily unavailable. Please try again later."
        )

    return redirect(url_for("dashboard_controller.dashboard"))
