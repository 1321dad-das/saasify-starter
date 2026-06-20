"""Dashboard routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta

from ..database import get_db
from ..models import User, Payment
from ..auth import get_current_user

router = APIRouter()


@router.get("/stats")
async def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get user dashboard statistics."""
    payments = db.query(Payment).filter(
        Payment.user_id == current_user.id,
        Payment.status == "completed",
    ).all()

    total_spent = sum(p.amount for p in payments)
    this_month = datetime.now(timezone.utc).replace(day=1)
    payments_this_month = [p for p in payments if p.created_at and p.created_at >= this_month]

    return {
        "user": current_user.to_dict(),
        "total_payments": len(payments),
        "total_spent": total_spent,
        "payments_this_month": len(payments_this_month),
        "active_plan": current_user.tier.value,
    }
