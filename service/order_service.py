from dao.order_dao import OrderDAO


class OrderService:
    def __init__(self):
        self.order_dao = OrderDAO()

    def get_orders(self, keyword="", status=""):
        return self.order_dao.get_orders(keyword=keyword, status=status)

    def get_order_details(self, order_id):
        item = self.order_dao.get_by_id(order_id)
        if not item:
            return None
        item.items = self.order_dao.get_order_items(order_id)
        return item

    def get_recent_orders(self, limit=5):
        return self.order_dao.get_recent_orders(limit)

    def get_orders_by_customer(self, customer_id):
        return self.order_dao.get_orders_by_customer(customer_id)

    def get_total_revenue(self):
        orders = self.order_dao.get_paid_orders()
        return round(
            sum(float(item.total_amount or 0) for item in orders), 2
        )
