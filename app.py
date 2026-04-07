"""
FastAPI Application - Control Work #2
Implements tasks 3.1, 3.2, 5.1, 5.2, 5.3, 5.4, 5.5
"""

import re
import uuid
import time
import secrets
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, HTTPException, Response, Header, Cookie, Request, Form
from fastapi.responses import JSONResponse
from pydantic import BaseModel, EmailStr, Field, field_validator
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

# =============================================================================
# App initialization
# =============================================================================

app = FastAPI(title="FAPI KR2 - Control Work #2")

# Secret key for session signing (in production, use environment variable)
SECRET_KEY = "super-secret-key-for-signing-sessions"
serializer = URLSafeTimedSerializer(secret_key=SECRET_KEY, salt="session-cookie")

# In-memory session storage: session_token -> user_data
sessions_db: dict[str, dict] = {}

# Mock user database for authentication
users_db = {
    "user123": {"username": "user123", "password": "password123", "email": "user123@example.com"},
    "admin": {"username": "admin", "password": "admin123", "email": "admin@example.com"},
}

# Sample products data (Task 3.2)
sample_product_1 = {
    "product_id": 123,
    "name": "Smartphone",
    "category": "Electronics",
    "price": 599.99
}

sample_product_2 = {
    "product_id": 456,
    "name": "Phone Case",
    "category": "Accessories",
    "price": 19.99
}

sample_product_3 = {
    "product_id": 789,
    "name": "Iphone",
    "category": "Electronics",
    "price": 1299.99
}

sample_product_4 = {
    "product_id": 101,
    "name": "Headphones",
    "category": "Accessories",
    "price": 99.99
}

sample_product_5 = {
    "product_id": 202,
    "name": "Smartwatch",
    "category": "Electronics",
    "price": 299.99
}

sample_products = [sample_product_1, sample_product_2, sample_product_3, sample_product_4, sample_product_5]

# =============================================================================
# Task 3.1 - UserCreate model and /create_user endpoint
# =============================================================================

class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, description="User name (required)")
    email: EmailStr = Field(..., description="Valid email address (required)")
    age: Optional[int] = Field(None, gt=0, description="Positive integer age (optional)")
    is_subscribed: Optional[bool] = Field(False, description="Newsletter subscription flag (optional)")


@app.post("/create_user", tags=["Task 3.1"])
async def create_user(user: UserCreate):
    """
    Accepts POST request with user data and returns the received information.
    """
    return {
        "name": user.name,
        "email": user.email,
        "age": user.age,
        "is_subscribed": user.is_subscribed,
    }

# =============================================================================
# Task 3.2 - Product endpoints
# =============================================================================

@app.get("/product/{product_id}", tags=["Task 3.2"])
async def get_product(product_id: int):
    """
    Returns product information based on product_id.
    """
    for product in sample_products:
        if product["product_id"] == product_id:
            return product
    raise HTTPException(status_code=404, detail=f"Product with id {product_id} not found")


@app.get("/products/search", tags=["Task 3.2"])
async def search_products(
    keyword: str,
    category: Optional[str] = None,
    limit: int = 10,
):
    """
    Searches products by keyword, optionally filtered by category and limited.
    """
    results = []
    keyword_lower = keyword.lower()
    
    for product in sample_products:
        if keyword_lower in product["name"].lower():
            if category is None or product["category"].lower() == category.lower():
                results.append(product)
    
    return results[:limit]

# =============================================================================
# Task 5.1 - Cookie-based authentication (basic)
# =============================================================================

@app.post("/login", tags=["Task 5.1"])
async def login(
    username: str = Form(...),
    password: str = Form(...),
    response: Response = None,
):
    """
    Login endpoint. Sets httponly session_token cookie on successful authentication.
    """
    user = users_db.get(username)
    if not user or user["password"] != password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    session_token = secrets.token_hex(32)
    sessions_db[session_token] = {"username": username}
    
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=False,  # Set True in production with HTTPS
        max_age=3600,
    )
    
    return {"message": "Login successful", "username": username}


@app.get("/user", tags=["Task 5.1"])
async def get_user(session_token: Optional[str] = Cookie(None)):
    """
    Protected route requiring valid session_token cookie.
    """
    if not session_token or session_token not in sessions_db:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    user_data = sessions_db[session_token]
    return {"username": user_data["username"], "profile": "User profile information"}

# =============================================================================
# Task 5.2 - Signed session tokens with itsdangerous
# =============================================================================

@app.post("/login_signed", tags=["Task 5.2"])
async def login_signed(
    username: str = Form(...),
    password: str = Form(...),
    response: Response = None,
):
    """
    Login endpoint with signed session token using itsdangerous.
    Format: <user_id>.<signature>
    """
    user = users_db.get(username)
    if not user or user["password"] != password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    user_id = str(uuid.uuid4())
    
    # Create signed token: itsdangerous handles signature automatically
    session_token = serializer.dumps(user_id)
    
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=False,
        max_age=3600,
    )
    
    return {"message": "Login successful", "user_id": user_id}


@app.get("/profile", tags=["Task 5.2"])
async def get_profile(session_token: Optional[str] = Cookie(None)):
    """
    Protected route with signed session token verification.
    """
    if not session_token:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    try:
        # itsdangerous verifies signature and extracts user_id
        user_id = serializer.loads(session_token, max_age=3600)
    except (BadSignature, SignatureExpired):
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    return {"user_id": user_id, "profile": "User profile with signed session"}

# =============================================================================
# Task 5.3 - Dynamic session expiration with activity tracking
# =============================================================================

SESSION_MAX_AGE = 300  # 5 minutes
SESSION_REFRESH_THRESHOLD = 180  # 3 minutes

@app.post("/login_session", tags=["Task 5.3"])
async def login_session(
    username: str = Form(...),
    password: str = Form(...),
    response: Response = None,
):
    """
    Login endpoint with dynamic session expiration.
    Cookie format: <user_id>.<timestamp>.<signature>
    """
    user = users_db.get(username)
    if not user or user["password"] != password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    user_id = str(uuid.uuid4())
    current_time = int(time.time())
    
    # Create payload: user_id.timestamp
    payload = f"{user_id}.{current_time}"
    
    # Sign the payload
    session_token = serializer.dumps(payload)
    
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=False,
        max_age=SESSION_MAX_AGE,
    )
    
    return {"message": "Login successful", "user_id": user_id}


@app.get("/profile_session", tags=["Task 5.3"])
async def get_profile_session(
    request: Request,
    response: Response,
    session_token: Optional[str] = Cookie(None),
):
    """
    Protected route with dynamic session expiration and activity tracking.
    """
    if not session_token:
        response.status_code = 401
        return {"message": "Invalid session"}
    
    try:
        # Verify signature and get payload
        payload = serializer.loads(session_token, max_age=SESSION_MAX_AGE)
    except SignatureExpired:
        response.status_code = 401
        return {"message": "Session expired"}
    except BadSignature:
        response.status_code = 401
        return {"message": "Invalid session"}
    
    # Parse payload: user_id.timestamp
    parts = payload.split(".")
    if len(parts) != 2:
        response.status_code = 401
        return {"message": "Invalid session"}
    
    user_id = parts[0]
    try:
        last_activity = int(parts[1])
    except ValueError:
        response.status_code = 401
        return {"message": "Invalid session"}
    
    current_time = int(time.time())
    elapsed = current_time - last_activity
    
    # Session expired if more than 5 minutes
    if elapsed >= SESSION_MAX_AGE:
        response.status_code = 401
        return {"message": "Session expired"}
    
    # Refresh session if between 3 and 5 minutes
    if SESSION_REFRESH_THRESHOLD <= elapsed < SESSION_MAX_AGE:
        new_payload = f"{user_id}.{current_time}"
        new_token = serializer.dumps(new_payload)
        
        response.set_cookie(
            key="session_token",
            value=new_token,
            httponly=True,
            secure=False,
            max_age=SESSION_MAX_AGE,
        )
    
    return {"user_id": user_id, "profile": "User profile with dynamic session"}

# =============================================================================
# Task 5.4 - Headers extraction endpoint
# =============================================================================

ACCEPT_LANGUAGE_PATTERN = re.compile(
    r'^[a-zA-Z]{1,8}(-[a-zA-Z0-9]{1,8})*(,[ ]*[a-zA-Z]{1,8}(-[a-zA-Z0-9]{1,8})*;q=[0-9](\.[0-9]+)?)*$'
)


@app.get("/headers_v1", tags=["Task 5.4"])
async def get_headers_v1(
    request: Request,
    user_agent: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None),
):
    """
    Extracts and returns User-Agent and Accept-Language headers.
    Returns 400 if required headers are missing.
    """
    if not user_agent:
        raise HTTPException(status_code=400, detail="Missing required header: User-Agent")
    
    if not accept_language:
        raise HTTPException(status_code=400, detail="Missing required header: Accept-Language")
    
    # Optional: validate Accept-Language format
    if not ACCEPT_LANGUAGE_PATTERN.match(accept_language):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid Accept-Language format: {accept_language}"
        )
    
    return {
        "User-Agent": user_agent,
        "Accept-Language": accept_language,
    }

# =============================================================================
# Task 5.5 - CommonHeaders model with /headers and /info endpoints
# =============================================================================

class CommonHeaders(BaseModel):
    """Pydantic model for common HTTP request headers."""
    user_agent: str = Header(..., alias="User-Agent")
    accept_language: str = Header(..., alias="Accept-Language")
    
    @field_validator("accept_language")
    @classmethod
    def validate_accept_language(cls, v):
        if not ACCEPT_LANGUAGE_PATTERN.match(v):
            raise ValueError(f"Invalid Accept-Language format: {v}")
        return v


@app.get("/headers", tags=["Task 5.5"])
async def get_headers(headers: CommonHeaders = Header()):
    """
    Returns extracted User-Agent and Accept-Language headers.
    """
    return {
        "User-Agent": headers.user_agent,
        "Accept-Language": headers.accept_language,
    }


@app.get("/info", tags=["Task 5.5"])
async def get_info(headers: CommonHeaders = Header()):
    """
    Returns headers info with a welcome message and X-Server-Time header.
    """
    current_server_time = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    
    response = JSONResponse(
        content={
            "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
            "headers": {
                "User-Agent": headers.user_agent,
                "Accept-Language": headers.accept_language,
            }
        }
    )
    response.headers["X-Server-Time"] = current_server_time
    
    return response
