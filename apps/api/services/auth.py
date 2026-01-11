import hashlib
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from sqlalchemy import and_
from models import RateLimit, Analysis, User, Subscription
from config import settings
import httpx

# Password hashing  
# Note: bcrypt has a 72-byte limit, passlib will auto-truncate
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


def hash_ip(ip: str) -> str:
    """Hash IP address for privacy."""
    return hashlib.sha256(ip.encode()).hexdigest()


def hash_password(password: str) -> str:
    """Hash a password for storing."""
    # Bcrypt has a max length of 72 bytes
    # Simply truncate string to 72 chars to be safe
    if len(password) > 72:
        password = password[:72]
    
    try:
        return pwd_context.hash(password)
    except ValueError as e:
        # If still too long, truncate more aggressively
        password = password[:50]
        return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def check_rate_limit(db: Session, ip: str, endpoint: str = "analyze") -> tuple[bool, str]:
    """Check if IP has exceeded rate limit."""
    ip_hashed = hash_ip(ip)
    
    # Check rate limits in last hour
    one_hour_ago = datetime.utcnow() - timedelta(hours=1)
    
    recent_limits = db.query(RateLimit).filter(
        and_(
            RateLimit.ip_hash == ip_hashed,
            RateLimit.endpoint == endpoint,
            RateLimit.window_start >= one_hour_ago
        )
    ).all()
    
    total_count = sum(limit.count for limit in recent_limits)
    
    if total_count >= settings.rate_limit_per_ip:
        return False, f"Rate limit exceeded. Maximum {settings.rate_limit_per_ip} requests per hour."
    
    # Update or create rate limit entry
    current_limit = db.query(RateLimit).filter(
        and_(
            RateLimit.ip_hash == ip_hashed,
            RateLimit.endpoint == endpoint,
            RateLimit.window_start >= one_hour_ago
        )
    ).first()
    
    if current_limit:
        current_limit.count += 1
    else:
        new_limit = RateLimit(
            ip_hash=ip_hashed,
            endpoint=endpoint,
            count=1,
            window_start=datetime.utcnow()
        )
        db.add(new_limit)
    
    db.commit()
    return True, ""


def check_analysis_quota(db: Session, ip: str, user_id: str = None) -> tuple[bool, str]:
    """Check if user/IP can perform analysis based on subscription."""
    # If user has active subscription, allow unlimited
    if user_id:
        subscription = db.query(Subscription).filter(
            and_(
                Subscription.user_id == user_id,
                Subscription.status == "active",
                Subscription.current_period_end > datetime.utcnow()
            )
        ).first()
        
        if subscription:
            return True, ""
    
    # Check free tier limit by IP
    ip_hashed = hash_ip(ip)
    analysis_count = db.query(Analysis).filter(
        Analysis.ip_hash == ip_hashed
    ).count()
    
    if analysis_count >= settings.free_analyses_limit:
        return False, f"Free tier limit reached ({settings.free_analyses_limit} analysis). Please subscribe for unlimited analyses."
    
    return True, ""


def get_or_create_guest_user(db: Session, ip: str) -> User:
    """Get or create a guest user for an IP."""
    ip_hashed = hash_ip(ip)
    
    # Try to find existing guest user by recent analysis
    recent_analysis = db.query(Analysis).filter(
        Analysis.ip_hash == ip_hashed
    ).order_by(Analysis.created_at.desc()).first()
    
    if recent_analysis and recent_analysis.user:
        return recent_analysis.user
    
    # Create new guest user
    user = User(is_guest=True, oauth_provider="guest")
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return user


# JWT Token Functions
def create_access_token(data: dict) -> str:
    """Create JWT access token."""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=settings.jwt_expiration_hours)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, 
        settings.jwt_secret_key, 
        algorithm=settings.jwt_algorithm
    )
    return encoded_jwt


def verify_token(token: str) -> Optional[dict]:
    """Verify and decode JWT token."""
    try:
        payload = jwt.decode(
            token, 
            settings.jwt_secret_key, 
            algorithms=[settings.jwt_algorithm]
        )
        return payload
    except JWTError:
        return None


async def verify_google_token(token: str) -> Optional[dict]:
    """Verify Google ID token and return user info."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://oauth2.googleapis.com/tokeninfo?id_token={token}"
            )
            if response.status_code == 200:
                return response.json()
            return None
    except Exception:
        return None


def get_or_create_oauth_user(
    db: Session, 
    email: str, 
    name: str, 
    picture: str,
    oauth_provider: str,
    oauth_id: str
) -> User:
    """Get or create user from OAuth data."""
    # Try to find existing user by email or oauth_id
    user = db.query(User).filter(
        (User.email == email) | (User.oauth_id == oauth_id)
    ).first()
    
    if user:
        # Update user info if needed
        user.name = name
        user.picture = picture
        user.oauth_provider = oauth_provider
        user.oauth_id = oauth_id
        user.is_guest = False
        db.commit()
        db.refresh(user)
        return user
    
    # Create new user
    user = User(
        email=email,
        name=name,
        picture=picture,
        oauth_provider=oauth_provider,
        oauth_id=oauth_id,
        is_guest=False
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return user


def create_user_with_password(
    db: Session,
    email: str,
    password: str,
    name: Optional[str] = None
) -> User:
    """Create a new user with email/password."""
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        raise ValueError("User with this email already exists")
    
    # Create new user
    user = User(
        email=email,
        password_hash=hash_password(password),
        name=name or email.split("@")[0],
        oauth_provider="credentials",
        is_guest=False
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return user


def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    """Authenticate a user with email/password."""
    user = db.query(User).filter(User.email == email).first()
    
    if not user:
        return None
    
    if not user.password_hash:
        return None  # User registered with OAuth, no password
    
    if not verify_password(password, user.password_hash):
        return None
    
    return user

