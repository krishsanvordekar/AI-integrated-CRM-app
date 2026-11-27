import os
from datetime import datetime, timedelta

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from dao.customer_dao import CustomerDAO
from dao.order_dao import OrderDAO
from dao.product_dao import ProductDAO


class AnalyticsService:
    def __init__(self):
        self.customer_dao = CustomerDAO()
        self.order_dao = OrderDAO()
        self.product_dao = ProductDAO()

        # Project uses a root-level static/ directory, not app/static/.
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.chart_directory = os.path.join(project_root, "static", "charts")
        os.makedirs(self.chart_directory, exist_ok=True)

    def get_dashboard_stats(self):
        total_customers = self.customer_dao.get_total_count()
        total_orders = self.order_dao.get_total_count()
        total_products = self.product_dao.get_total_count()

        paid_orders = self.order_dao.get_paid_orders()
        total_revenue = sum(
            float(item.total_amount or 0) for item in paid_orders
        )

        at_risk_customers = self.customer_dao.get_at_risk_customers()
        low_stock_products = self.product_dao.get_low_stock_products(5)

        return {
            "total_customers": total_customers,
            "total_orders": total_orders,
            "total_products": total_products,
            "total_revenue": round(total_revenue, 2),
            "at_risk_customers": len(at_risk_customers),
            "low_stock_products": len(low_stock_products)
        }

    def generate_revenue_chart(self):
        orders = self.order_dao.get_paid_orders()
        monthly_revenue = {}

        for item in orders:
            if not item.order_date:
                continue
            month_key = item.order_date.strftime("%Y-%m")
            monthly_revenue[month_key] = (
                monthly_revenue.get(month_key, 0.0)
                + float(item.total_amount or 0)
            )

        month_keys = sorted(monthly_revenue.keys())[-6:]
        labels = [
            datetime.strptime(key, "%Y-%m").strftime("%b %Y")
            for key in month_keys
        ]
        values = [monthly_revenue[key] for key in month_keys]

        fig, ax = plt.subplots(figsize=(9, 4))
        if labels:
            ax.plot(labels, values, marker="o", linewidth=2)
            ax.grid(axis="y", alpha=0.25)
        else:
            ax.text(0.5, 0.5, "No paid revenue data yet",
                    ha="center", va="center", transform=ax.transAxes)
            ax.set_xticks([])
            ax.set_yticks([])

        ax.set_title("Monthly Revenue")
        ax.set_xlabel("Month")
        ax.set_ylabel("Revenue")
        fig.autofmt_xdate(rotation=30)
        fig.tight_layout()

        chart_path = os.path.join(self.chart_directory, "revenue.png")
        fig.savefig(chart_path, dpi=140, bbox_inches="tight")
        plt.close(fig)

        # Relative to Flask's static folder; template passes this to url_for.
        return "charts/revenue.png"

    def generate_segment_chart(self):
        segment_counts = self.customer_dao.get_segment_counts()

        # If segment assignment rows have not been generated yet, derive
        # display-only segments from the customer data instead of showing a blank chart.
        if not segment_counts:
            customers = self.customer_dao.get_all()
            derived = {"High value": 0, "Repeat": 0, "New": 0}
            for item in customers:
                orders_count = int(item.total_orders or 0)
                spending = float(item.total_spending or 0)
                if spending >= 10000 or orders_count >= 5:
                    derived["High value"] += 1
                elif orders_count >= 2:
                    derived["Repeat"] += 1
                else:
                    derived["New"] += 1
            segment_counts = {name: count for name, count in derived.items() if count}

        labels = list(segment_counts.keys())
        values = list(segment_counts.values())

        fig, ax = plt.subplots(figsize=(6, 4))
        if labels and sum(values) > 0:
            ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
        else:
            ax.text(0.5, 0.5, "No customer records to segment",
                    ha="center", va="center", transform=ax.transAxes)
            ax.set_xticks([])
            ax.set_yticks([])

        ax.set_title("Customer Segments")
        fig.tight_layout()

        chart_path = os.path.join(self.chart_directory, "segments.png")
        fig.savefig(chart_path, dpi=140, bbox_inches="tight")
        plt.close(fig)

        return "charts/segments.png"

    def get_top_customers(self, limit=5):
        return self.customer_dao.get_top_customers(limit)

    def get_revenue_for_period(self, days=30):
        start_date = datetime.utcnow() - timedelta(days=days)
        orders = self.order_dao.get_paid_orders_since(start_date)
        return round(
            sum(float(item.total_amount or 0) for item in orders), 2
        )
