from fastapi import APIRouter, Depends, HTTPException, Request, Header
from sqlalchemy.orm import Session
from database import get_db
from config import settings
from models import User, Subscription
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import stripe

router = APIRouter(prefix="/v1/billing", tags=["billing"])

# Configure Stripe
if settings.stripe_secret_key:
    stripe.api_key = settings.stripe_secret_key


class CheckoutSessionRequest(BaseModel):
    user_id: Optional[str] = None
    success_url: str
    cancel_url: str


class CheckoutSessionResponse(BaseModel):
    checkout_url: str
    session_id: str


class SubscriptionStatus(BaseModel):
    is_subscribed: bool
    status: Optional[str] = None
    current_period_end: Optional[str] = None
    analyses_remaining: Optional[int] = None


@router.post("/create-checkout-session", response_model=CheckoutSessionResponse)
async def create_checkout_session(
    request: CheckoutSessionRequest,
    db: Session = Depends(get_db)
):
    """Create a Stripe checkout session for subscription."""
    if not settings.stripe_secret_key or not settings.stripe_price_id:
        raise HTTPException(
            status_code=501,
            detail="Stripe is not configured. Please set STRIPE_SECRET_KEY and STRIPE_PRICE_ID."
        )
    
    try:
        # Get or create user
        user_id = request.user_id
        if not user_id:
            # Create guest user
            user = User(is_guest=True)
            db.add(user)
            db.commit()
            db.refresh(user)
            user_id = user.id
        else:
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
        
        # Create Stripe checkout session
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price': settings.stripe_price_id,
                'quantity': 1,
            }],
            mode='subscription',
            success_url=request.success_url + '?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=request.cancel_url,
            client_reference_id=user_id,
            metadata={
                'user_id': user_id
            }
        )
        
        return {
            'checkout_url': session.url,
            'session_id': session.id
        }
        
    except stripe.error.StripeError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create checkout session: {str(e)}")


@router.post("/webhook")
async def stripe_webhook(
    request: Request,
    stripe_signature: str = Header(None, alias="stripe-signature"),
    db: Session = Depends(get_db)
):
    """Handle Stripe webhooks."""
    if not settings.stripe_webhook_secret:
        raise HTTPException(status_code=501, detail="Webhook secret not configured")
    
    payload = await request.body()
    
    try:
        event = stripe.Webhook.construct_event(
            payload, stripe_signature, settings.stripe_webhook_secret
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")
    
    # Handle events
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        user_id = session.get('client_reference_id') or session['metadata'].get('user_id')
        
        if user_id and session.get('subscription'):
            # Retrieve subscription details
            subscription = stripe.Subscription.retrieve(session['subscription'])
            
            # Update or create subscription record
            db_subscription = db.query(Subscription).filter(
                Subscription.user_id == user_id
            ).first()
            
            if db_subscription:
                db_subscription.stripe_customer_id = session['customer']
                db_subscription.stripe_subscription_id = subscription.id
                db_subscription.status = 'active'
                db_subscription.current_period_end = datetime.fromtimestamp(
                    subscription.current_period_end
                )
            else:
                db_subscription = Subscription(
                    user_id=user_id,
                    stripe_customer_id=session['customer'],
                    stripe_subscription_id=subscription.id,
                    status='active',
                    current_period_end=datetime.fromtimestamp(
                        subscription.current_period_end
                    )
                )
                db.add(db_subscription)
            
            db.commit()
    
    elif event['type'] == 'customer.subscription.deleted':
        subscription = event['data']['object']
        
        # Update subscription status
        db_subscription = db.query(Subscription).filter(
            Subscription.stripe_subscription_id == subscription.id
        ).first()
        
        if db_subscription:
            db_subscription.status = 'cancelled'
            db.commit()
    
    elif event['type'] == 'customer.subscription.updated':
        subscription = event['data']['object']
        
        # Update subscription
        db_subscription = db.query(Subscription).filter(
            Subscription.stripe_subscription_id == subscription.id
        ).first()
        
        if db_subscription:
            db_subscription.status = subscription.status
            db_subscription.current_period_end = datetime.fromtimestamp(
                subscription.current_period_end
            )
            db.commit()
    
    return {"status": "success"}


@router.get("/status", response_model=SubscriptionStatus)
async def get_subscription_status(
    user_id: Optional[str] = None,
    request: Request = None,
    db: Session = Depends(get_db)
):
    """Get subscription status for a user."""
    from services.auth import hash_ip, check_analysis_quota
    from models import Analysis
    
    # Default response for non-subscribed
    response = {
        'is_subscribed': False,
        'status': None,
        'current_period_end': None,
        'analyses_remaining': None
    }
    
    # Check if user has active subscription
    if user_id:
        subscription = db.query(Subscription).filter(
            Subscription.user_id == user_id,
            Subscription.status == 'active'
        ).first()
        
        if subscription and subscription.current_period_end > datetime.utcnow():
            response['is_subscribed'] = True
            response['status'] = subscription.status
            response['current_period_end'] = subscription.current_period_end.isoformat()
            return response
    
    # Check free tier remaining
    client_ip = request.client.host if request else "127.0.0.1"
    ip_hashed = hash_ip(client_ip)
    
    analysis_count = db.query(Analysis).filter(
        Analysis.ip_hash == ip_hashed
    ).count()
    
    response['analyses_remaining'] = max(0, settings.free_analyses_limit - analysis_count)
    
    return response

