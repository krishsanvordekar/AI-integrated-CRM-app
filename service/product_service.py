
from dao.product_dao import ProductDAO


class ProductService:

    def __init__(self):
        self.product_dao = ProductDAO()

    def get_products(self, keyword="", stock_status=""):

        return self.product_dao.get_products(
            keyword=keyword,
            stock_status=stock_status
        )

    def get_product_by_id(self, product_id):

        return self.product_dao.get_by_id(product_id)

    def get_low_stock_products(self, threshold=5):

        return self.product_dao.get_low_stock_products(threshold)

    def get_total_products(self):

        return self.product_dao.get_total_count()

    def get_out_of_stock_products(self):

        return self.product_dao.get_out_of_stock_products()
