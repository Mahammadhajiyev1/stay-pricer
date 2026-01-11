from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from database import get_db
from services.auth import (
    verify_google_token, 
    get_or_create_oauth_user,
    create_user_with_password,
    authenticate_user,
    create_access_token,
    verify_token
)
from models import User

router = APIRouter(prefix="/auth", tags=["auth"])


class GoogleLoginRequest(BaseModel):
    credential: str  # Google ID token


class RegisterRequest(BaseModel):
    email: str
    password: str
    name: Optional[str] = None


class LoginRequest(BaseModel):
    email: str
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


@router.post("/google", response_model=AuthResponse)
async def google_login(
    request: GoogleLoginRequest,
    db: Session = Depends(get_db)
):
    """
    Authenticate user with Google OAuth token.
    
    The frontend (NextAuth) sends the Google ID token,
    we verify it and create/update our user.
    """
    # Verify Google token
    google_data = await verify_google_token(request.credential)
    
    if not google_data:
        raise HTTPException(status_code=401, detail="Invalid Google token")
    
    # Extract user info
    email = google_data.get("email")
    name = google_data.get("name", email.split("@")[0])
    picture = google_data.get("picture", "")
    oauth_id = google_data.get("sub")  # Google's user ID
    
    if not email or not oauth_id:
        raise HTTPException(status_code=400, detail="Missing required user data")
    
    # Get or create user
    user = get_or_create_oauth_user(
        db=db,
        email=email,
        name=name,
        picture=picture,
        oauth_provider="google",
        oauth_id=oauth_id
    )
    
    # Create JWT token
    access_token = create_access_token(
        data={
            "user_id": user.id,
            "email": user.email,
            "oauth_provider": user.oauth_provider
        }
    )
    
    return AuthResponse(
        access_token=access_token,
        user={
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "picture": user.picture,
            "is_guest": user.is_guest
        }
    )


@router.get("/me")
async def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """Get current authenticated user."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "picture": user.picture,
        "is_guest": user.is_guest,
        "oauth_provider": user.oauth_provider
    }


@router.post("/register", response_model=AuthResponse)
async def register(
    request: RegisterRequest,
    db: Session = Depends(get_db)
):
    """Register a new user with email/password."""
    try:
        # Create user
        user = create_user_with_password(
            db=db,
            email=request.email,
            password=request.password,
            name=request.name
        )
        
        # Create JWT token
        access_token = create_access_token(
            data={
                "user_id": user.id,
                "email": user.email,
                "oauth_provider": user.oauth_provider
            }
        )
        
        return AuthResponse(
            access_token=access_token,
            user={
                "id": user.id,
                "email": user.email,
                "name": user.name,
                "picture": user.picture,
                "is_guest": user.is_guest
            }
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/login", response_model=AuthResponse)
async def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):
    """Login with email/password."""
    user = authenticate_user(db, request.email, request.password)
    
    if not user:
        raise HTTPException(
            status_code=401, 
            detail="Incorrect email or password"
        )
    
    # Create JWT token
    access_token = create_access_token(
        data={
            "user_id": user.id,
            "email": user.email,
            "oauth_provider": user.oauth_provider
        }
    )
    
    return AuthResponse(
        access_token=access_token,
        user={
            "id": user.id,
            "email": user.email,
            "name": user.name,
            "picture": user.picture,
            "is_guest": user.is_guest
        }
    )


@router.post("/logout")
async def logout():
    """Logout endpoint (client-side token removal)."""
    return {"message": "Logged out successfully"}

