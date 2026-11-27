
from datetime import datetime, timedelta

from sqlalchemy import or_, func

from config.database import db
from models.customer import customer
from models.customer_segment import customer_segment
from sqlalchemy import func, or_, case
from models.order import order

class CustomerDAO:

    def get_all(self):
        return customer.query.order_by(
            customer.customer_id.desc()
        ).all()

    def get_by_id(self, customer_id):
        return db.session.get(customer, customer_id)

    def get_by_email(self, email):
        return customer.query.filter_by(email=email).first()

    def get_by_woocommerce_id(self, woo_customer_id):
        return customer.query.filter_by(
            woo_customer_id=woo_customer_id
        ).first()

    

    def get_total_count(self):
        return customer.query.count()

    def get_at_risk_customers(self):

        cutoff_date = datetime.utcnow() - timedelta(days=90)

        return customer.query.filter(
            customer.total_orders > 0,
            or_(
                customer.last_purchase_date == None,
                customer.last_purchase_date < cutoff_date
            )
        ).all()

    def get_segment_counts(self):

        results = db.session.query(
            customer_segment.segment_name,
            func.count(func.distinct(customer_segment.customer_id))
        ).group_by(
            customer_segment.segment_name
        ).all()

        return {
            name: count for name, count in results
        }

    
    def get_top_customers(self, limit=5):

        paid_amount = func.coalesce(
            func.sum(
                case(
                    (
                        order.payment_status.in_(
                            ["paid", "completed", "processing"]
                        ),
                        order.total_amount
                    ),
                    else_=0
                )
            ),
            0
        )

        results = (
            db.session.query(
                customer,
                paid_amount.label("calculated_spending")
            )
            .outerjoin(
                order,
                order.customer_id == customer.customer_id
            )
            .group_by(customer.customer_id)
            .order_by(paid_amount.desc())
            .limit(limit)
            .all()
        )

        top_customers = []

        for customer_record, calculated_spending in results:

            # Use the greater of stored spending and linked order spending.
            stored_spending = float(
                customer_record.total_spending or 0
            )

            order_spending = float(calculated_spending or 0)

            customer_record.calculated_spending = max(
                stored_spending,
                order_spending
            )

            top_customers.append(customer_record)

        return top_customers


    def upsert_woocommerce_customer(self, data):

        try:
            existing = self.get_by_woocommerce_id(
                data["woo_customer_id"]
            )

            if not existing:
                existing = self.get_by_email(data.get("email"))

            if existing:
                for key, value in data.items():
                    if hasattr(existing, key):
                        setattr(existing, key, value)
            else:
                existing = customer(**data)
                db.session.add(existing)

            db.session.commit()

            return existing.customer_id

        except Exception:
            db.session.rollback()
            raise

    
    def _get_customer_spending(self, customer_id):
        """Calculate spending from paid WooCommerce orders."""

        amount = (
            db.session.query(
                func.coalesce(func.sum(order.total_amount), 0)
            )
            .filter(
                order.customer_id == customer_id,
                func.lower(order.payment_status).in_(
                    ["paid", "completed", "processing"]
                )
            )
            .scalar()
        )

        return float(amount or 0)


    def _get_customer_segment(self, customer_record, spending):
        """Assign a segment based on customer purchase behaviour."""

        now = datetime.utcnow()
        last_purchase = customer_record.last_purchase_date

        if spending >= 10000:
            return "VIP"

        if (
            customer_record.total_orders > 0
            and last_purchase
            and (now - last_purchase).days >= 90
        ):
            return "At Risk"

        if customer_record.total_orders >= 5:
            return "Loyal"

        if customer_record.total_orders > 0:
            return "Regular"

        return "New"


    def _enrich_customer(self, customer_record):
        """Attach calculated spending and segment to a customer."""

        spending = self._get_customer_spending(
            customer_record.customer_id
        )

        customer_record.total_spent = spending
        customer_record.calculated_spending = spending

        segment_name = self._get_customer_segment(
            customer_record,
            spending
        )

        customer_record.segment = segment_name

        # Update the stored customer spending.
        customer_record.total_spending = spending

        # Keep one current segment record per customer.
        existing_segments = (
            customer_segment.query
            .filter_by(customer_id=customer_record.customer_id)
            .order_by(customer_segment.assigned_at.desc())
            .all()
        )

        if existing_segments:
            existing_segments[0].segment_name = segment_name

            for old_segment in existing_segments[1:]:
                db.session.delete(old_segment)
        else:
            db.session.add(
                customer_segment(
                    customer_id=customer_record.customer_id,
                    segment_name=segment_name,
                    monetary_score=spending
                )
            )

        return customer_record

    
    def get_customers(self, keyword="", segment=""):

        query = customer.query

        if keyword:
            search = f"%{keyword}%"

            query = query.filter(
                or_(
                    customer.first_name.ilike(search),
                    customer.last_name.ilike(search),
                    customer.email.ilike(search)
                )
            )

        customer_records = query.order_by(
            customer.customer_id.desc()
        ).all()

        enriched_customers = []

        for customer_record in customer_records:
            enriched = self._enrich_customer(customer_record)

            if not segment or enriched.segment.lower() == segment.lower():
                enriched_customers.append(enriched)

        db.session.commit()

        return enriched_customers


    def get_by_segment(self, segment_name):

        return self.get_customers(
            keyword="",
            segment=segment_name
        )


