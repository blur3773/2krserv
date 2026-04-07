# FAPI KR2 - Control Work #2

FastAPI application implementing various endpoints and authentication mechanisms.

## Tasks Implemented

- **Task 3.1**: User creation endpoint with Pydantic validation
- **Task 3.2**: Product retrieval and search endpoints
- **Task 5.1**: Basic cookie-based authentication
- **Task 5.2**: Signed session tokens using `itsdangerous`
- **Task 5.3**: Dynamic session expiration with activity tracking
- **Task 5.4**: HTTP headers extraction endpoint
- **Task 5.5**: CommonHeaders Pydantic model with reusable header extraction

## Installation

```bash
pip install -r requirements.txt
```

## Running the Application

```bash
uvicorn app:app --reload
```

The API will be available at `http://localhost:8000`.

## API Documentation

Interactive API docs (Swagger UI): `http://localhost:8000/docs`

Alternative docs (ReDoc): `http://localhost:8000/redoc`

## Endpoints

### Task 3.1
- `POST /create_user` - Create user with validation

### Task 3.2
- `GET /product/{product_id}` - Get product by ID
- `GET /products/search?keyword=&category=&limit=` - Search products

### Task 5.1
- `POST /login` - Login with basic cookie session
- `GET /user` - Protected route requiring session cookie

### Task 5.2
- `POST /login_signed` - Login with signed session token
- `GET /profile` - Protected route with signature verification

### Task 5.3
- `POST /login_session` - Login with dynamic session expiration
- `GET /profile_session` - Protected route with activity-based refresh

### Task 5.4
- `GET /headers_v1` - Extract and return request headers

### Task 5.5
- `GET /headers` - Extract headers using CommonHeaders model
- `GET /info` - Return headers with welcome message and X-Server-Time

## Testing with curl

### Task 3.1 - Create User
```bash
curl -X POST http://localhost:8000/create_user \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice", "email": "alice@example.com", "age": 30, "is_subscribed": true}'
```

### Task 3.2 - Get Product
```bash
curl http://localhost:8000/product/123
```

### Task 3.2 - Search Products
```bash
curl "http://localhost:8000/products/search?keyword=phone&category=Electronics&limit=5"
```

### Task 5.1 - Login
```bash
curl -X POST http://localhost:8000/login \
  -d "username=user123&password=password123" -v
```

### Task 5.1 - Get User (with cookie)
```bash
curl http://localhost:8000/user -b "session_token=<token_from_login>"
```

### Task 5.4 - Get Headers
```bash
curl http://localhost:8000/headers_v1 \
  -H "User-Agent: Mozilla/5.0" \
  -H "Accept-Language: en-US,en;q=0.9"
```

### Task 5.5 - Get Info
```bash
curl http://localhost:8000/info \
  -H "User-Agent: Mozilla/5.0" \
  -H "Accept-Language: en-US,en;q=0.9" -v
```
