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

app = FastAPI(title="FAPI KR2 - Контрольная работа №2")

SECRET_KEY = "super-secret-key-for-signing-sessions"
serializer = URLSafeTimedSerializer(secret_key=SECRET_KEY, salt="session-cookie")

sessions_db: dict[str, dict] = {}

users_db = {
    "user123": {"username": "user123", "password": "password123", "email": "user123@example.com"},
    "admin": {"username": "admin", "password": "admin123", "email": "admin@example.com"},
}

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


class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, description="Имя пользователя (обязательно)")
    email: EmailStr = Field(..., description="Адрес электронной почты (обязательно)")
    age: Optional[int] = Field(None, gt=0, description="Возраст — положительное целое число (необязательно)")
    is_subscribed: Optional[bool] = Field(False, description="Подписка на рассылку (необязательно)")


@app.post("/create_user", tags=["Задание 3.1"])
async def create_user(user: UserCreate):
    return {
        "name": user.name,
        "email": user.email,
        "age": user.age,
        "is_subscribed": user.is_subscribed,
    }


@app.get("/product/{product_id}", tags=["Задание 3.2"])
async def get_product(product_id: int):
    for product in sample_products:
        if product["product_id"] == product_id:
            return product
    raise HTTPException(status_code=404, detail=f"Товар с id {product_id} не найден")


@app.get("/products/search", tags=["Задание 3.2"])
async def search_products(
    keyword: str,
    category: Optional[str] = None,
    limit: int = 10,
):
    results = []
    keyword_lower = keyword.lower()

    for product in sample_products:
        if keyword_lower in product["name"].lower():
            if category is None or product["category"].lower() == category.lower():
                results.append(product)

    return results[:limit]


@app.post("/login", tags=["Задание 5.1"])
async def login(
    username: str = Form(...),
    password: str = Form(...),
    response: Response = None,
):
    user = users_db.get(username)
    if not user or user["password"] != password:
        raise HTTPException(status_code=401, detail="Неверные учётные данные")

    session_token = secrets.token_hex(32)
    sessions_db[session_token] = {"username": username}

    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=False,
        max_age=3600,
    )

    return {"message": "Вход выполнен успешно", "username": username}


@app.get("/user", tags=["Задание 5.1"])
async def get_user(session_token: Optional[str] = Cookie(None)):
    if not session_token or session_token not in sessions_db:
        raise HTTPException(status_code=401, detail="Unauthorized")

    user_data = sessions_db[session_token]
    return {"username": user_data["username"], "profile": "Информация профиля пользователя"}


@app.post("/login_signed", tags=["Задание 5.2"])
async def login_signed(
    username: str = Form(...),
    password: str = Form(...),
    response: Response = None,
):
    user = users_db.get(username)
    if not user or user["password"] != password:
        raise HTTPException(status_code=401, detail="Неверные учётные данные")

    user_id = str(uuid.uuid4())
    session_token = serializer.dumps(user_id)

    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=False,
        max_age=3600,
    )

    return {"message": "Вход выполнен успешно", "user_id": user_id}


@app.get("/profile", tags=["Задание 5.2"])
async def get_profile(session_token: Optional[str] = Cookie(None)):
    if not session_token:
        raise HTTPException(status_code=401, detail="Unauthorized")

    try:
        user_id = serializer.loads(session_token, max_age=3600)
    except (BadSignature, SignatureExpired):
        raise HTTPException(status_code=401, detail="Unauthorized")

    return {"user_id": user_id, "profile": "Профиль с подписанной сессией"}


SESSION_MAX_AGE = 300
SESSION_REFRESH_THRESHOLD = 180


@app.post("/login_session", tags=["Задание 5.3"])
async def login_session(
    username: str = Form(...),
    password: str = Form(...),
    response: Response = None,
):
    user = users_db.get(username)
    if not user or user["password"] != password:
        raise HTTPException(status_code=401, detail="Неверные учётные данные")

    user_id = str(uuid.uuid4())
    current_time = int(time.time())

    payload = f"{user_id}.{current_time}"
    session_token = serializer.dumps(payload)

    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=False,
        max_age=SESSION_MAX_AGE,
    )

    return {"message": "Вход выполнен успешно", "user_id": user_id}


@app.get("/profile_session", tags=["Задание 5.3"])
async def get_profile_session(
    request: Request,
    response: Response,
    session_token: Optional[str] = Cookie(None),
):
    if not session_token:
        response.status_code = 401
        return {"message": "Invalid session"}

    try:
        payload = serializer.loads(session_token, max_age=SESSION_MAX_AGE)
    except SignatureExpired:
        response.status_code = 401
        return {"message": "Session expired"}
    except BadSignature:
        response.status_code = 401
        return {"message": "Invalid session"}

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

    if elapsed >= SESSION_MAX_AGE:
        response.status_code = 401
        return {"message": "Session expired"}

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

    return {"user_id": user_id, "profile": "Профиль с динамической сессией"}


ACCEPT_LANGUAGE_PATTERN = re.compile(
    r'^[a-zA-Z]{1,8}(-[a-zA-Z0-9]{1,8})*(,[ ]*[a-zA-Z]{1,8}(-[a-zA-Z0-9]{1,8})*;q=[0-9](\.[0-9]+)?)*$'
)


@app.get("/headers_v1", tags=["Задание 5.4"])
async def get_headers_v1(
    request: Request,
    user_agent: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None),
):
    if not user_agent:
        raise HTTPException(status_code=400, detail="Отсутствует обязательный заголовок: User-Agent")

    if not accept_language:
        raise HTTPException(status_code=400, detail="Отсутствует обязательный заголовок: Accept-Language")

    if not ACCEPT_LANGUAGE_PATTERN.match(accept_language):
        raise HTTPException(
            status_code=400,
            detail=f"Неверный формат Accept-Language: {accept_language}"
        )

    return {
        "User-Agent": user_agent,
        "Accept-Language": accept_language,
    }


class CommonHeaders(BaseModel):
    user_agent: str = Header(..., alias="User-Agent")
    accept_language: str = Header(..., alias="Accept-Language")

    @field_validator("accept_language")
    @classmethod
    def validate_accept_language(cls, v):
        if not ACCEPT_LANGUAGE_PATTERN.match(v):
            raise ValueError(f"Неверный формат Accept-Language: {v}")
        return v


@app.get("/headers", tags=["Задание 5.5"])
async def get_headers(headers: CommonHeaders = Header()):
    return {
        "User-Agent": headers.user_agent,
        "Accept-Language": headers.accept_language,
    }


@app.get("/info", tags=["Задание 5.5"])
async def get_info(headers: CommonHeaders = Header()):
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
