# FAPI KR2 - Контрольная работа №2

Приложение FastAPI, реализующее конечные точки и механизмы аутентификации.

## Реализованные задания

- **Задание 3.1**: Создание пользователя с валидацией через Pydantic
- **Задание 3.2**: Получение и поиск товаров
- **Задание 5.1**: Базовая аутентификация на основе cookie
- **Задание 5.2**: Подписанные сессионные токены через `itsdangerous`
- **Задание 5.3**: Динамическое время жизни сессии с отслеживанием активности
- **Задание 5.4**: Извлечение HTTP-заголовков
- **Задание 5.5**: Модель CommonHeaders с переиспользуемым извлечением заголовков

## Установка

```bash
pip install -r requirements.txt
```

## Запуск приложения

```bash
uvicorn app:app --reload
```

API будет доступно по адресу `http://localhost:8000`.

## Документация API

Интерактивная документация (Swagger UI): `http://localhost:8000/docs`

Альтернативная документация (ReDoc): `http://localhost:8000/redoc`

## Эндпоинты

### Задание 3.1
- `POST /create_user` — Создание пользователя с валидацией

### Задание 3.2
- `GET /product/{product_id}` — Получить товар по ID
- `GET /products/search?keyword=&category=&limit=` — Поиск товаров

### Задание 5.1
- `POST /login` — Вход с базовой cookie-сессией
- `GET /user` — Защищённый маршрут, требующий cookie сессии

### Задание 5.2
- `POST /login_signed` — Вход с подписанным сессионным токеном
- `GET /profile` — Защищённый маршрут с проверкой подписи

### Задание 5.3
- `POST /login_session` — Вход с динамическим временем жизни сессии
- `GET /profile_session` — Защищённый маршрут с обновлением по активности

### Задание 5.4
- `GET /headers_v1` — Извлечение и возврат заголовков запроса

### Задание 5.5
- `GET /headers` — Извлечение заголовков через модель CommonHeaders
- `GET /info` — Возврат заголовков с приветствием и X-Server-Time

## Тестирование через curl

### Задание 3.1 — Создание пользователя
```bash
curl -X POST http://localhost:8000/create_user \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice", "email": "alice@example.com", "age": 30, "is_subscribed": true}'
```

### Задание 3.2 — Получить товар
```bash
curl http://localhost:8000/product/123
```

### Задание 3.2 — Поиск товаров
```bash
curl "http://localhost:8000/products/search?keyword=phone&category=Electronics&limit=5"
```

### Задание 5.1 — Вход
```bash
curl -X POST http://localhost:8000/login \
  -d "username=user123&password=password123" -v
```

### Задание 5.1 — Получить пользователя (с cookie)
```bash
curl http://localhost:8000/user -b "session_token=<токен_из_входа>"
```

### Задание 5.4 — Получить заголовки
```bash
curl http://localhost:8000/headers_v1 \
  -H "User-Agent: Mozilla/5.0" \
  -H "Accept-Language: en-US,en;q=0.9"
```

### Задание 5.5 — Получить информацию
```bash
curl http://localhost:8000/info \
  -H "User-Agent: Mozilla/5.0" \
  -H "Accept-Language: en-US,en;q=0.9" -v
```
