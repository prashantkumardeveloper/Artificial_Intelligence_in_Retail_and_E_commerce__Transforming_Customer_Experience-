"""Local Conversational AI Customer Support Engine.

Uses deterministic intent classification + SQLite live lookups for order tracking,
product catalog search, policy FAQs, and support ticket escalation.
Operates 100% locally without external paid LLM APIs.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from src.config import DEVELOPER_INFO
from src.database import (
    get_order_by_id,
    get_orders_by_customer,
    log_chat_interaction,
    search_products,
)

ORDER_ID_PATTERN = re.compile(r"\bORD-\d{3,6}\b", re.IGNORECASE)
CUST_ID_PATTERN = re.compile(r"\bCUST-\d{3,6}\b", re.IGNORECASE)


FAQ_KNOWLEDGE_BASE = {
    "return_refund": (
        "**30-Day Hassle-Free Return & Refund Policy**\n\n"
        "- **Return Window**: Eligible items can be returned within **30 days** of delivery in unused condition with original packaging.\n"
        "- **Instant Pickup**: Free doorstep pickup is scheduled within 24–48 hours of request approval.\n"
        "- **Refund Timeline**: Refunds are credited within **3–5 business days** to your original payment method (or instantly to Store Wallet).\n"
        "- **Non-Returnable**: Opened consumable supplements and personal hygiene items unless damaged in transit."
    ),
    "shipping_info": (
        "**Shipping & Delivery Information**\n\n"
        "- **Standard Delivery (Free above ₹999)**: 3–5 business days across India via BlueDart, Delhivery, or DTDC.\n"
        "- **Express 24–48h Delivery**: Available in metro cities for ₹99 (Free for Gold & Platinum loyalty members).\n"
        "- **Live Tracking**: Share any Order ID (e.g., `ORD-1002`) here to check real-time status and carrier tracking number."
    ),
    "payment_emi": (
        "**Accepted Payment Methods & Security**\n\n"
        "- **UPI**: Google Pay, PhonePe, Paytm, BHIM (zero surcharge).\n"
        "- **Cards & Net Banking**: Visa, Mastercard, RuPay, Amex, and 50+ Indian banks.\n"
        "- **No-Cost EMI**: Available on orders above ₹3,000 for 3 or 6 months.\n"
        "- **Cash on Delivery (COD)**: Supported up to ₹15,000."
    ),
    "cancellation": (
        "**Order Cancellation & Modification**\n\n"
        "- Orders in **Processing** status can be cancelled immediately with a 100% refund.\n"
        "- Once marked **Shipped** or **Out for Delivery**, cancellation isn't possible, but you can refuse delivery or initiate a free 30-day return.\n"
        "- Provide your `ORD-XXXX` ID if you'd like me to check whether an order is still eligible for cancellation."
    ),
    "human_escalation": (
        "**Human Support & Ticket Escalation**\n\n"
        "You can raise a formal support ticket directly using the **Create Support Ticket** panel on this page, "
        "or reach our developer & technical support desk:\n"
        f"- **Developer / Support Lead**: {DEVELOPER_INFO.name}\n"
        f"- **Email**: [{DEVELOPER_INFO.email}]({DEVELOPER_INFO.email_href})\n"
        f"- **Phone**: [{DEVELOPER_INFO.phone}]({DEVELOPER_INFO.phone_href})"
    ),
}


class RetailSupportChatbot:
    """Explainable rule + keyword NLU support assistant backed by SQLite."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.db_path = db_path

    def classify_intent(self, message: str) -> str:
        """Classify user message into a deterministic support intent."""
        text = message.lower().strip()

        if ORDER_ID_PATTERN.search(message) or CUST_ID_PATTERN.search(message):
            if any(w in text for w in ("cancel", "stop", "abort")):
                return "cancellation_order"
            return "order_tracking"

        if any(w in text for w in ("hello", "hi ", "hey", "good morning", "good evening")) or text in {"hi", "hello", "hey"}:
            return "greeting"
        if any(w in text for w in ("track", "where is my order", "order status", "delivery status", "shipment")):
            return "order_tracking"
        if any(w in text for w in ("return", "refund", "exchange", "replace", "money back", "damaged")):
            return "return_refund"
        if any(w in text for w in ("shipping", "delivery time", "courier", "express", "free delivery", "dispatch")):
            return "shipping_info"
        if any(w in text for w in ("pay", "upi", "emi", "card", "cod", "cash on delivery", "billing", "invoice")):
            return "payment_emi"
        if any(w in text for w in ("cancel", "modify order", "change address")):
            return "cancellation"
        if any(w in text for w in ("human", "agent", "representative", "ticket", "support team", "escalate", "contact")):
            return "human_escalation"
        if any(w in text for w in ("recommend", "buy", "price", "stock", "available", "have ", "search", "looking for", "product")):
            return "product_search"
        return "product_or_faq_fallback"

    def respond(self, message: str, session_id: str = "default") -> dict[str, Any]:
        """Process a customer query, query SQLite if applicable, log interaction, and return reply."""
        clean_msg = message.strip()
        if not clean_msg:
            return {
                "intent": "empty",
                "reply": "Please enter a question, product keyword, or Order ID (e.g., `ORD-1002`).",
                "metadata": {},
            }

        intent = self.classify_intent(clean_msg)
        metadata: dict[str, Any] = {}

        if intent == "greeting":
            reply = (
                "Hello! Welcome to **RetailMind AI Support**. I can look up live order statuses (`ORD-1001`–`ORD-1150`), "
                "search our product catalog, explain shipping/return/payment policies, or help you open a support ticket."
            )

        elif intent in {"order_tracking", "cancellation_order"}:
            order_match = ORDER_ID_PATTERN.search(clean_msg)
            cust_match = CUST_ID_PATTERN.search(clean_msg)

            if order_match:
                oid = order_match.group(0).upper()
                order = get_order_by_id(oid, db_path=self.db_path)
                if order:
                    metadata["order"] = order
                    cancel_note = ""
                    if intent == "cancellation_order":
                        if order["status"] == "Processing":
                            cancel_note = "\n\n✅ **Cancellation Eligibility**: Because this order is still in `Processing`, it is eligible for immediate cancellation. Please submit a ticket below with your Order ID to finalize."
                        else:
                            cancel_note = f"\n\nℹ️ **Cancellation Note**: This order is currently `{order['status']}`. Instant cancellation is closed, but our 30-day free return applies once delivered."

                    reply = (
                        f"📦 **Order Lookup Result for `{order['order_id']}`**\n\n"
                        f"- **Customer**: {order['customer_name']} (`{order['customer_id']}`)\n"
                        f"- **Item**: {order['product_name']} × {order['quantity']}\n"
                        f"- **Total Amount**: ₹{order['total_amount']:,.2f} ({order['payment_method']})\n"
                        f"- **Current Status**: **{order['status']}**\n"
                        f"- **Carrier & Tracking**: {order['carrier']} — `{order['tracking_number']}`\n"
                        f"- **Order Date**: {order['order_date']} | **Est. Delivery**: {order['estimated_delivery']}"
                        f"{cancel_note}"
                    )
                else:
                    reply = (
                        f"I couldn't find an order matching **`{oid}`** in our database. "
                        "Demo orders range from `ORD-1001` to `ORD-1150`. Please verify the ID or create a support ticket."
                    )
            elif cust_match:
                cid = cust_match.group(0).upper()
                orders = get_orders_by_customer(cid, db_path=self.db_path)
                if orders:
                    lines = [
                        f"- `{o['order_id']}`: {o['product_name']} — **{o['status']}** (₹{o['total_amount']:,.2f}, Est: {o['estimated_delivery']})"
                        for o in orders
                    ]
                    reply = f"📋 **Recent Orders for `{cid}`**:\n\n" + "\n".join(lines)
                else:
                    reply = f"No recent orders found for customer `{cid}`."
            else:
                reply = (
                    "I'd be happy to check your order status! Please share your **Order ID** "
                    "(format: `ORD-1002`, between `ORD-1001` and `ORD-1150`) or your Customer ID (`CUST-1001`)."
                )

        elif intent in FAQ_KNOWLEDGE_BASE:
            reply = FAQ_KNOWLEDGE_BASE[intent]

        else:
            # Try live catalog search before general fallback
            products = search_products(clean_msg, limit=4, db_path=self.db_path)
            if products:
                metadata["products"] = products
                lines = []
                for p in products:
                    stock_txt = f"In Stock ({p['stock']} units)" if p["stock"] > 0 else "Out of Stock"
                    lines.append(
                        f"- **{p['name']}** (`{p['product_id']}`) — ₹{p['current_price']:,.2f} | "
                        f"⭐ {p['rating']} ({p['reviews_count']} reviews) | {stock_txt}"
                    )
                reply = (
                    f"🔍 **Matching Products in Live Catalog ({len(products)} found):**\n\n"
                    + "\n".join(lines)
                    + "\n\nWould you like personalized alternatives or dynamic pricing insights on any of these?"
                )
            else:
                reply = (
                    "I searched our catalog and policy base but didn't find an exact match for that query.\n\n"
                    "Here is what I can help with right away:\n"
                    "- **Track an Order**: e.g., *'Track ORD-1002'*\n"
                    "- **Search Products**: e.g., *'wireless headphones'*, *'air fryer'*, *'yoga mat'*\n"
                    "- **Store Policies**: Returns, Shipping, UPI/EMI Payments, Cancellations\n"
                    "- **Support Ticket**: Use the ticket form on the right to escalate to a human agent."
                )

        log_chat_interaction(
            session_id=session_id,
            user_message=clean_msg,
            detected_intent=intent,
            bot_reply=reply,
            db_path=self.db_path,
        )
        return {"intent": intent, "reply": reply, "metadata": metadata}


def get_chatbot(db_path: Path | str | None = None) -> RetailSupportChatbot:
    """Factory helper returning a RetailSupportChatbot instance."""
    return RetailSupportChatbot(db_path=db_path)
