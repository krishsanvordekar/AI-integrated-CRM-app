import os
from datetime import datetime

import requests
from dotenv import load_dotenv
from requests_oauthlib import OAuth1

from dao.customer_dao import CustomerDAO
from dao.order_dao import OrderDAO
from dao.product_dao import ProductDAO
from dao.sync_log_dao import SyncLogDAO


load_dotenv()


class WooCommerceService:
    """Connect to WooCommerce and synchronize store data into the CRM."""

    def __init__(self):
        self.store_url = os.getenv(
            "WOOCOMMERCE_STORE_URL", ""
        ).strip().rstrip("/")

        self.consumer_key = os.getenv(
            "WOOCOMMERCE_CONSUMER_KEY", ""
        ).strip()

        self.consumer_secret = os.getenv(
            "WOOCOMMERCE_CONSUMER_SECRET", ""
        ).strip()

        self.customer_dao = CustomerDAO()
        self.order_dao = OrderDAO()
        self.product_dao = ProductDAO()
        self.sync_log_dao = SyncLogDAO()

        self.api_url = (
            f"{self.store_url}/wp-json/wc/v3"
            if self.store_url else ""
        )

        # WooCommerce's query-string OAuth 1.0a authentication is useful
        # for local HTTP development environments where HTTPS is unavailable.
        self.auth = None
        if self.consumer_key and self.consumer_secret:
            self.auth = OAuth1(
                self.consumer_key,
                client_secret=self.consumer_secret,
                signature_method="HMAC-SHA1",
                signature_type="QUERY"
            )

    def _validate_configuration(self):
        if not self.api_url:
            raise ValueError("WOOCOMMERCE_STORE_URL is not configured.")

        if not self.consumer_key or not self.consumer_secret:
            raise ValueError(
                "WooCommerce consumer key and secret are not configured."
            )

        if self.auth is None:
            raise ValueError("WooCommerce authentication could not be initialized.")

    def _get(self, endpoint, params=None):
        """Send an authenticated GET request to the WooCommerce REST API."""
        self._validate_configuration()

        url = f"{self.api_url}/{endpoint.lstrip('/')}"

        response = requests.get(
            url,
            auth=self.auth,
            params=params or {},
            timeout=30
        )

        if response.status_code == 401:
            raise PermissionError(
                "WooCommerce returned 401 Unauthorized. Check that the "
                "consumer key and secret are correct, the key is active, "
                "and its associated WordPress user has permission to read "
                "WooCommerce data."
            )

        if response.status_code == 403:
            raise PermissionError(
                "WooCommerce returned 403 Forbidden. Check the REST API "
                "key permissions and the associated WordPress user's role."
            )

        response.raise_for_status()
        return response.json()

    def test_connection(self):
        """Test credentials against a read-only WooCommerce endpoint."""
        try:
            self._get("products", {"per_page": 1})
            print("WooCommerce connection successful!")
            return True

        except Exception as error:
            print("WOOCOMMERCE CONNECTION ERROR:", str(error))
            return False

    def get_connection_status(self):
        return self.test_connection()

    def _get_all_records(self, endpoint):
        """Fetch all pages of records from a WooCommerce endpoint."""
        records = []
        page = 1
        per_page = 100

        while True:
            batch = self._get(
                endpoint,
                {
                    "per_page": per_page,
                    "page": page
                }
            )

            if not batch:
                break

            if not isinstance(batch, list):
                raise ValueError(
                    f"Unexpected response from WooCommerce endpoint: {endpoint}"
                )

            records.extend(batch)

            if len(batch) < per_page:
                break

            page += 1

        return records

    @staticmethod
    def _parse_woo_date(value):
        """Convert WooCommerce ISO date strings to naive Python datetimes."""
        if not value:
            return None

        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            # The existing CRM models generally use timezone-naive datetimes.
            return parsed.replace(tzinfo=None)
        except (AttributeError, TypeError, ValueError):
            return None

        
    def sync_customers(self):

        customers = self._get_all_records("customers")
        orders = self._get_all_records("orders")
        print("\n========== CUSTOMER API DEBUG ==========")

        if customers:
            print("CUSTOMER DATA:")
            print(customers[0])

        if orders:
            print("\nORDER DATA:")
            print("WooCommerce customer ID:", orders[0].get("customer"))
            print("Billing information:", orders[0].get("billing"))
            print("Shipping information:", orders[0].get("shipping"))

        print("========================================\n")

        # Build an address lookup using WooCommerce orders.
        order_addresses = {}

        for woo_order in orders:

            billing = woo_order.get("billing") or {}
            shipping = woo_order.get("shipping") or {}

            email = (
                billing.get("email")
                or woo_order.get("billing", {}).get("email")
                or ""
            ).strip().lower()

            if not email:
                continue

            address_data = {
                "phone": billing.get("phone") or "",
                "address": (
                    billing.get("address_1")
                    or shipping.get("address_1")
                    or ""
                ),
                "address_2": (
                    billing.get("address_2")
                    or shipping.get("address_2")
                    or ""
                ),
                "city": billing.get("city") or shipping.get("city") or "",
                "state": billing.get("state") or shipping.get("state") or "",
                "postcode": (
                    billing.get("postcode")
                    or shipping.get("postcode")
                    or ""
                ),
                "country": (
                    billing.get("country")
                    or shipping.get("country")
                    or ""
                ),
                "company": billing.get("company") or ""
            }

            order_date = woo_order.get("date_created") or ""

            # Keep the most recent order's address.
            existing = order_addresses.get(email)

            if not existing or order_date > existing["date"]:
                order_addresses[email] = {
                    "date": order_date,
                    "data": address_data
                }

        synced_count = 0

        for woo_customer in customers:

            billing = woo_customer.get("billing") or {}

            email = (
                woo_customer.get("email") or ""
            ).strip().lower()

            order_address = order_addresses.get(email, {})
            fallback = order_address.get("data", {})

            customer_data = {
                "woo_customer_id": woo_customer["id"],
                "first_name": woo_customer.get("first_name", ""),
                "last_name": woo_customer.get("last_name", ""),
                "email": woo_customer.get("email", ""),

                "phone": (
                    billing.get("phone")
                    or fallback.get("phone")
                    or ""
                ),

                "address": (
                    billing.get("address_1")
                    or fallback.get("address")
                    or ""
                ),

                "address_2": (
                    billing.get("address_2")
                    or fallback.get("address_2")
                    or ""
                ),

                "city": (
                    billing.get("city")
                    or fallback.get("city")
                    or ""
                ),

                "state": (
                    billing.get("state")
                    or fallback.get("state")
                    or ""
                ),

                "postcode": (
                    billing.get("postcode")
                    or fallback.get("postcode")
                    or ""
                ),

                "country": (
                    billing.get("country")
                    or fallback.get("country")
                    or ""
                ),

                "company": (
                    billing.get("company")
                    or fallback.get("company")
                    or ""
                ),

                "total_orders": int(
                    woo_customer.get("orders_count", 0) or 0
                ),

                "total_spending": float(
                    woo_customer.get("total_spent", 0) or 0
                ),

                "last_purchase_date": None
            }

            self.customer_dao.upsert_woocommerce_customer(
                customer_data
            )

            synced_count += 1

        return synced_count


    def sync_products(self):

        products = self._get_all_records("products")

        for woo_product in products:

            categories = woo_product.get("categories") or []
            images = woo_product.get("images") or []

            category_name = (
                categories[0].get("name", "")
                if categories else ""
            )

            image_url = (
                images[0].get("src")
                if images else None
            )

            product_data = {
                "woo_product_id": woo_product["id"],

                "product_name": woo_product.get("name", ""),

                "sku": woo_product.get("sku") or None,

                "description": (
                    woo_product.get("description")
                    or woo_product.get("short_description")
                    or ""
                ),

                "category": category_name,

                "product_type": woo_product.get("type", ""),

                "permalink": woo_product.get("permalink", ""),

                "image_url": image_url,

                "price": float(
                    woo_product.get("price") or 0
                ),

                "regular_price": float(
                    woo_product.get("regular_price") or 0
                ),

                "sale_price": float(
                    woo_product.get("sale_price") or 0
                ),

                "stock_quantity": (
                    woo_product.get("stock_quantity")
                ),

                "stock_status": (
                    woo_product.get("stock_status") or "unknown"
                ),

                "manage_stock": bool(
                    woo_product.get("manage_stock", False)
                )
            }

            self.product_dao.upsert_woocommerce_product(
                product_data
            )

        return len(products)

    def sync_orders(self):
        orders = self._get_all_records("orders")

        for woo_order in orders:
            billing = woo_order.get("billing") or {}
            email = billing.get("email", "").strip()

            crm_customer = (
                self.customer_dao.get_by_email(email)
                if email else None
            )

            order_data = {
                "woo_order_id": woo_order["id"],
                "customer_id": (
                    crm_customer.customer_id if crm_customer else None
                ),
                "order_date": self._parse_woo_date(
                    woo_order.get("date_created")
                ),
                "total_amount": float(woo_order.get("total") or 0),
                "payment_status": woo_order.get("status", ""),
                "order_status": woo_order.get("status", "")
            }

            self.order_dao.upsert_woocommerce_order(
                order_data,
                woo_order.get("line_items", [])
            )

        return len(orders)

    def sync_data(self, sync_type):
        """Synchronize one data type and record the result in sync history."""
        sync_functions = {
            "customers": self.sync_customers,
            "orders": self.sync_orders,
            "products": self.sync_products
        }

        try:
            if sync_type not in sync_functions:
                raise ValueError(
                    "Invalid synchronization type. "
                    "Use customers, products or orders."
                )

            records_synced = sync_functions[sync_type]()

            self.sync_log_dao.add_log(
                sync_type=sync_type,
                records_synced=records_synced,
                sync_status="SUCCESS",
                error_message=None
            )

            print(
                f"WooCommerce {sync_type} sync successful: "
                f"{records_synced} records."
            )
            return True

        except Exception as error:
            error_message = str(error)
            print(f"WooCommerce {sync_type} sync failed:", error_message)

            try:
                self.sync_log_dao.add_log(
                    sync_type=sync_type,
                    records_synced=0,
                    sync_status="FAILED",
                    error_message=error_message[:1000]
                )
            except Exception as log_error:
                print("Could not save sync failure log:", str(log_error))

            return False

    def sync_all(self):
        """Synchronize customers, products and then orders."""
        success = True

        # Customers are synchronized first so orders can be linked by email.
        for sync_type in ("customers", "products", "orders"):
            if not self.sync_data(sync_type):
                success = False

        return success

    def get_sync_history(self):
        return self.sync_log_dao.get_all()
