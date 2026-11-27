
from dao.customer_dao import CustomerDAO
from dao.order_dao import OrderDAO
from dao.recommendation_dao import RecommendationDAO

from datetime import datetime


class CustomerService:

    def __init__(self):
        self.customer_dao = CustomerDAO()
        self.order_dao = OrderDAO()
        self.recommendation_dao = RecommendationDAO()

    def get_customers(self, keyword="", segment=""):
        return self.customer_dao.get_customers(
            keyword=keyword,
            segment=segment
        )

    def get_customer_details(self, customer_id):

        customer = self.customer_dao.get_by_id(customer_id)

        if not customer:
            return None

        orders = self.order_dao.get_orders_by_customer(
            customer_id
        )

        customer.orders = orders

        # Calculate spending from valid orders.
        paid_statuses = {
            "paid",
            "processing",
            "completed"
        }

        valid_orders = [
            item for item in orders
            if str(item.payment_status or "").lower()
            in paid_statuses
        ]

        total_spending = sum(
            float(item.total_amount or 0)
            for item in valid_orders
        )

        customer.calculated_spending = round(
            total_spending, 2
        )

        customer.total_spent = round(
            total_spending, 2
        )

        # Find most recent valid purchase.
        purchase_dates = [
            item.order_date
            for item in valid_orders
            if item.order_date
        ]

        customer.display_last_purchase = (
            max(purchase_dates)
            if purchase_dates else None
        )

        # Calculate customer segment.
        last_purchase = customer.display_last_purchase
        now = datetime.utcnow()

        if total_spending >= 10000:
            segment = "VIP"

        elif (
            last_purchase
            and (now - last_purchase).days >= 90
        ):
            segment = "At Risk"

        elif len(valid_orders) >= 5:
            segment = "Loyal"

        elif len(valid_orders) > 0:
            segment = "Regular"

        else:
            segment = "New"

        customer.segment = segment

        customer.valid_order_count = len(valid_orders)

        customer.recommendations = (
            self.recommendation_dao.get_by_customer(
                customer_id
            )
        )

        return customer

    def get_customers_by_segment(self, segment_name):
        return self.customer_dao.get_by_segment(
            segment_name
        )

    def calculate_customer_spending(self, customer_id):

        orders = self.order_dao.get_orders_by_customer(
            customer_id
        )

        paid_statuses = {
            "paid",
            "processing",
            "completed"
        }

        total_spending = sum(
            float(item.total_amount or 0)
            for item in orders
            if str(item.payment_status or "").lower()
            in paid_statuses
        )

        return round(total_spending, 2)
