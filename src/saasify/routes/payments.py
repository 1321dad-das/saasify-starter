"""Payment routes — checkout, portal, webhook."""

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User
from ..auth import get_current_user
from ..payments import payment_service, PRICES
from ..config import settings

router = APIRouter()


@router.post("/create-checkout")
async def create_checkout(
    plan: str = "pro_monthly",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a Stripe checkout session."""
    price_id = PRICES.get(plan)
    if not price_id:
        raise HTTPException(status_code=400, detail=f"Unknown plan: {plan}")

    result = await payment_service.create_checkout_session(
        user=current_user,
        price_id=price_id,
        success_url=f"{settings.app_url}/dashboard?payment=success",
        cancel_url=f"{settings.app_url}/pricing?payment=cancelled",
        db=db,
    )
    return result


@router.get("/plans")
async def get_plans():
    return {
        "plans": [
            {"id": "free", "name": "Free", "price": 0, "features": ["Basic features", "1 project"]},
            {"id": "pro_monthly", "name": "Pro", "price": 29, "interval": "month", "features": ["Everything in Free", "Unlimited projects", "Priority support"]},
            {"id": "pro_yearly", "name": "Pro Annual", "price": 290, "interval": "year", "features": ["Everything in Pro", "2 months free"]},
        ]
    }


@router.post("/webhook")
async def webhook(request: Request, db: Session = Depends(get_db)):
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature", "")
    return await payment_service.handle_webhook(
        payload, sig_header, settings.stripe_webhook_secret, db
    )
