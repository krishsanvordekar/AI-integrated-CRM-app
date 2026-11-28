
import os

from dotenv import load_dotenv
from google import genai

from dao.customer_dao import CustomerDAO
from dao.order_dao import OrderDAO
from dao.ai_interaction_dao import AIInteractionDAO


load_dotenv()


class AIService:

    def __init__(self):

        self.customer_dao = CustomerDAO()
        self.order_dao = OrderDAO()
        self.ai_interaction_dao = AIInteractionDAO()

        api_key = os.getenv("GEMINI_API_KEY")

        self.client = (
            genai.Client(api_key=api_key)
            if api_key else None
        )

        self.model_name = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.8-flash"
        )

        self.business_insights_cache = None
        self.dashboard_insight_cache = None

    def _generate_response(self, prompt):

        if not self.client:
            return (
                "AI service is not configured. "
                "Please configure GEMINI_API_KEY."
            )

        try:

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )

            return response.text or "No response generated."

        except Exception as error:

            error_message = str(error).lower()

            if (
                "429" in error_message
                or "resource_exhausted" in error_message
                or "quota" in error_message
            ):
                return (
                    "Gemini API quota has been exhausted. "
                    "Please wait for your quota to reset or "
                    "check your Google AI Studio billing and limits. "
                    "Your existing CRM data is safe."
                )

            print("GEMINI API ERROR:", str(error))

            return (
                "AI service is temporarily unavailable. "
                "Please try again later."
            )

    def get_dashboard_insight(self):

        if self.dashboard_insight_cache:
            return self.dashboard_insight_cache

        stats = {
            "customers": self.customer_dao.get_total_count(),
            "orders": self.order_dao.get_total_count(),
            "at_risk": len(
                self.customer_dao.get_at_risk_customers()
            )
        }

        prompt = f"""
        You are a business intelligence assistant for an e-commerce CRM.

        Analyze these business statistics:

        Total customers: {stats['customers']}
        Total orders: {stats['orders']}
        At-risk customers: {stats['at_risk']}

        Provide:
        1. One short business observation.
        2. One possible business risk.
        3. One actionable recommendation.

        Do not invent revenue or customer behaviour data.
        """

        result = self._generate_response(prompt)

        if not result.startswith(("Gemini API quota", "AI service")):
            self.dashboard_insight_cache = result

        return result

    def analyze_customer(self, customer_id):

        customer = self.customer_dao.get_by_id(customer_id)

        if not customer:
            return "Customer not found."

        orders = self.order_dao.get_orders_by_customer(customer_id)

        order_summary = []

        for order in orders:

            order_summary.append({
                "date": str(order.order_date),
                "amount": float(order.total_amount or 0),
                "status": str(order.order_status)
            })

        prompt = f"""
        Analyze this e-commerce customer.

        Customer:
        Name: {customer.first_name} {customer.last_name}
        Total orders: {customer.total_orders}
        Total spending: {customer.total_spending}
        Last purchase: {customer.last_purchase_date}

        Order history:
        {order_summary}

        Explain:
        1. Purchase behaviour.
        2. Customer value.
        3. Possible retention risk.
        4. Recommended next action.

        Base your response only on the provided data.
        Clearly mention when information is insufficient.
        """

        return self._generate_response(prompt)

    def generate_marketing_message(self, customer_id):

        customer = self.customer_dao.get_by_id(customer_id)

        if not customer:
            return "Customer not found."

        prompt = f"""
        Create a personalized e-commerce marketing message.

        Customer name: {customer.first_name}
        Total orders: {customer.total_orders}
        Total spending: {customer.total_spending}
        Last purchase: {customer.last_purchase_date}

        Generate:
        1. A short email subject.
        2. A friendly personalized message.
        3. A suitable call to action.

        Do not invent discounts, offers or products.
        Return the message as a draft for human review.
        """

        return self._generate_response(prompt)

    def ask_assistant(self, query):

        if not query.strip():
            return "Please enter a question."

        stats = self.get_dashboard_context()

        prompt = f"""
        You are CommercePilot AI, an intelligent CRM assistant.

        Available business data:
        {stats}

        User question:
        {query}

        Answer clearly and practically.
        Use only the supplied business information.
        If the requested information is unavailable, say so.
        Do not invent business statistics.
        """

        answer = self._generate_response(prompt)

        if not answer.startswith((
            "Gemini API quota",
            "AI service"
        )):
            self.ai_interaction_dao.add_interaction(
                query=query,
                response=answer,
                model_name=self.model_name
            )

        return answer

    def get_dashboard_context(self):

        return {
            "total_customers": self.customer_dao.get_total_count(),
            "total_orders": self.order_dao.get_total_count(),

            "at_risk_customers": len(
                self.customer_dao.get_at_risk_customers()
            ),

            "top_customers": [
                {
                    "name": f"{c.first_name} {c.last_name}",
                    "spending": float(c.total_spending or 0)
                }
                for c in self.customer_dao.get_top_customers(5)
            ]
        }

    def get_interaction_history(self):
        return self.ai_interaction_dao.get_all()

    def get_business_insights(self):

        if self.business_insights_cache:
            return self.business_insights_cache

        context = self.get_dashboard_context()

        prompt = f"""
        Analyze this e-commerce CRM data:

        {context}

        Give five concise business insights.
        For each insight, provide an observation and a practical action.
        Do not invent missing data.
        """

        result = self._generate_response(prompt)

        if not result.startswith(("Gemini API quota", "AI service")):
            self.business_insights_cache = result

        return result
