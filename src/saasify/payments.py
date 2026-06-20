"""Stripe payment integration."""

import stripe
from typing import Optional
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from loguru import logger

from .config import settings
from .database import get_db
from .models import User, Payment, SubscriptionTier

stripe.api_key = settings.stripe_api_key if hasattr(settings, 'stripe_api_key') else ""

# Price IDs (configure these in your Stripe dashboard)
PRICES = {
    "pro_monthly": "price_pro_monthly_id",
    "pro_yearly": "price_pro_yearly_id",
    "enterprise_monthly": "price_enterprise_monthly_id",
}


class PaymentService:
    """Handles Stripe payment flows."""

    @staticmethod
    async def create_checkout_session(
        user: User,
        price_id: str,
        success_url: str,
        cancel_url: str,
        db: Session,
    ) -> dict:
        """Create a Stripe Checkout session."""
        try:
            # Get or create Stripe customer
            customer_id = await PaymentService._get_or_create_customer(user, db)

            session = stripe.checkout.Session.create(
                customer=customer_id,
                payment_method_types=["card"],
                line_items=[{"price": price_id, "quantity": 1}],
                mode="subscription",
                success_url=success_url + "?session_id={CHECKOUT_SESSION_ID}",
                cancel_url=cancel_url,
                metadata={"user_id": user.id},
            )

            # Record pending payment
            payment = Payment(
                user_id=user.id,
                stripe_session_id=session.id,
                stripe_customer_id=customer_id,
                amount=0,  # Will be updated via webhook
                currency="usd",
                status="pending",
            )
            db.add(payment)
            db.commit()

            return {"url": session.url, "session_id": session.id}

        except stripe.error.StripeError as e:
            logger.error(f"Stripe error: {e}")
            raise HTTPException(status_code=400, detail=str(e))

    @staticmethod
    async def _get_or_create_customer(user: User, db: Session) -> str:
        """Get existing Stripe customer or create one."""
        # Check if user has previous payments with customer ID
        existing = db.query(Payment).filter(
            Payment.user_id == user.id,
            Payment.stripe_customer_id.isnot(None),
        ).first()

        if existing:
            return existing.stripe_customer_id

        # Create new Stripe customer
        customer = stripe.Customer.create(
            email=user.email,
            metadata={"user_id": user.id},
        )
        return customer.id

    @staticmethod
    async def handle_webhook(payload: bytes, signature: str, webhook_secret: str, db: Session):
        """Handle Stripe webhook events."""
        try:
            event = stripe.Webhook.construct_event(payload, signature, webhook_secret)
        except stripe.error.SignatureVerificationError:
            raise HTTPException(status_code=400, detail="Invalid signature")

        session = event["data"]["object"]

        if event["type"] == "checkout.session.completed":
            # Update payment status
            payment = db.query(Payment).filter(
                Payment.stripe_session_id == session["id"]
            ).first()
            if payment:
                payment.status = "completed"
                payment.amount = session.get("amount_total", 0) / 100

                # Upgrade user tier
                user = db.query(User).filter(User.id == payment.user_id).first()
                if user:
                    user.tier = SubscriptionTier(payment.tier)
                db.commit()
                logger.info(f"Payment completed for user {payment.user_id}")

        elif event["type"] == "customer.subscription.deleted":
            # Downgrade user
            customer_id = session["customer"]
            payment = db.query(Payment).filter(
                Payment.stripe_customer_id == customer_id,
                Payment.status == "completed",
            ).order_by(Payment.created_at.desc()).first()
            if payment:
                user = db.query(User).filter(User.id == payment.user_id).first()
                if user:
                    user.tier = SubscriptionTier.free
                    db.commit()
                    logger.info(f"Subscription cancelled for user {user.id}")

        return {"status": "ok"}


payment_service = PaymentService()
