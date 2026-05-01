# RBAC Authentication & Authorization System API

## 📋 Описание проекта

Это **backend-приложение** с собственной системой аутентификации и авторизации, разработанной **с нуля** (не используя встроенные фреймворк-решения "из коробки").

Приложение реализует:
- ✅ Управление пользователями (регистрация, вход, выход, удаление аккаунта)
- ✅ Кастомную систему разграничения прав доступа (RBAC - Role-Based Access Control)
- ✅ Mock-endpoints бизнес-объектов с проверкой прав (товары, заказы)

**Стек технологий**: FastAPI, SQLAlchemy, PostgreSQL, JWT, bcrypt, Alembic

---

## 🏗️ Архитектура системы управления доступом

### Database Schema

```
┌─────────────────────────────────────────────────────────────────┐
│                          USERS                                   │
├─────────────────────────────────────────────────────────────────┤
│ id (PK)                                                          │
│ first_name, last_name, middle_name                              │
│ email (UNIQUE)                                                  │
│ password_hash (bcrypt)                                          │
│ is_active (boolean) - для мягкого удаления                     │
│ role_id (FK → roles.id)                                         │
│ created_at (timestamp)                                          │
└──────────────────┬───────────────────────────────────────────────┘
                   │ (Many-to-One)
                   │
┌──────────────────▼───────────────────────────────────────────────┐
│                          ROLES                                    │
├─────────────────────────────────────────────────────────────────┤
│ id (PK)                                                          │
│ name (UNIQUE) - 'admin', 'manager', 'user', 'guest'             │
│ description                                                     │
│ created_at (timestamp)                                          │
└──────────────────┬───────────────────────────────────────────────┘
                   │ (One-to-Many)
                   │
         ┌─────────▼──────────┐
         │                    │
┌────────▼────────────────────▼────────────────┐
│         ACCESS_RULES (Правила доступа)      │
├──────────────────────────────────────────────┤
│ id (PK)                                      │
│ role_id (FK → roles.id)                      │
│ element_id (FK → rule_elements.id)           │
│ read_permission (boolean)                    │ ← Может смотреть свои
│ read_all_permission (boolean)                │ ← Может смотреть все
│ create_permission (boolean)                  │ ← Может создавать
│ update_permission (boolean)                  │ ← Может редактировать свои
│ update_all_permission (boolean)              │ ← Может редактировать все
│ delete_permission (boolean)                  │ ← Может удалять свои
│ delete_all_permission (boolean)              │ ← Может удалять все
└──────────────────────┬──────────────────────┘
                       │ (Many-to-One)
                       │
┌──────────────────────▼──────────────────────┐
│        RULE_ELEMENTS (Ресурсы/Объекты)     │
├──────────────────────────────────────────────┤
│ id (PK)                                      │
│ name - 'users', 'items', 'orders' и т.д.    │
│ description                                 │
│ created_at (timestamp)                      │
└──────────────────────────────────────────────┘
```

### Логика проверки прав доступа

```python
# Пример проверки прав:
# Может ли пользователь с role_id прочитать все товары?

access_rule = db.query(AccessRule).filter(
    AccessRule.role_id == user.role_id,
    AccessRule.element_id == Element.ITEMS
).first()

if access_rule and access_rule.read_all_permission:
    # Выдаём все товары
    return all_items
else:
    # HTTP 403 Forbidden
    raise HTTPException(status_code=403, detail="Access denied")
```

---

## 🚀 Установка и запуск

### 1. Клонирование и подготовка

```bash
# Перейди в папку проекта
cd test-task-effective-mobile-python

# Создай виртуальное окружение
python3 -m venv venv

# Активируй виртуальное окружение
source venv/bin/activate  # macOS/Linux
# или
venv\Scripts\activate  # Windows

# Установи зависимости
pip install -r requirements.txt
```

### 2. Переменные окружения

Создай файл `.env`:

```env
# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/rbac_db

# Security
SECRET_KEY=your_super_secret_key_change_this_in_production

# JWT Settings
TOKEN_EXPIRE_MINUTES=30

# Debug
DEBUG=True
```

### 3. База данных (PostgreSQL)

#### Вариант A: Используя Docker Compose (рекомендуется)

```bash
docker-compose up -d
```

Это запустит PostgreSQL контейнер с правильными настройками.

#### Вариант B: PostgreSQL установлен локально

```bash
# Создай базу данных
createdb rbac_db

# Убедись, что PostgreSQL запущен на localhost:5432
# с пользователем postgres и паролем postgres
```

### 4. Миграции БД (Alembic)

```bash
# Применить все миграции
alembic upgrade head

# Или создать новую миграцию (если добавил новые модели)
alembic revision --autogenerate -m "descriptive message"
```

### 5. Запуск приложения

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Или просто:
```bash
uvicorn app.main:app --reload
```

---

## 📚 API Документация

### 🔗 Интерактивная документация

После запуска приложения, открой:

- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

Там можно протестировать все endpoints прямо в браузере.

### 🔐 Аутентификация (Authentication)

#### Регистрация

```bash
POST /api/auth/register

Body (JSON):
{
  "first_name": "John",
  "last_name": "Doe",
  "middle_name": "Michael",  # Optional
  "email": "john@example.com",
  "password": "securepassword123",
  "password_repeat": "securepassword123"
}

Responses:
201 Created - Пользователь успешно зарегистрирован
400 Bad Request - Email уже существует / Пароли не совпадают
```

#### Вход в систему (Login)

```bash
POST /api/auth/login

Body (JSON):
{
  "email": "john@example.com",
  "password": "securepassword123"
}

Response (200 OK):
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "is_active": true,
    "role_id": 2
  }
}

Responses:
401 Unauthorized - Неверный email/пароль
```

#### Мой профиль

```bash
GET /api/auth/me
Authorization: Bearer {access_token}

Response (200 OK):
{
  "id": 1,
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "is_active": true,
  "role_id": 2,
  "created_at": "2024-01-15T10:30:00Z"
}

Responses:
401 Unauthorized - Токен невалиден/истёк
```

#### Обновление профиля

```bash
PUT /api/auth/me
Authorization: Bearer {access_token}

Body (JSON):
{
  "first_name": "Jane",
  "last_name": "Smith",
  "email": "jane@example.com"  # Optional
}

Response (200 OK):
{
  "id": 1,
  "email": "jane@example.com",
  "first_name": "Jane",
  "last_name": "Smith",
  "is_active": true,
  "role_id": 2,
  "created_at": "2024-01-15T10:30:00Z"
}

Responses:
400 Bad Request - Email уже существует
401 Unauthorized - Токен невалиден
```

#### Удаление аккаунта (Мягкое удаление)

```bash
DELETE /api/auth/me
Authorization: Bearer {access_token}

Response (204 No Content)

# При мягком удалении:
# - is_active = False
# - Пользователь больше НЕ может войти
# - Данные остаются в БД (история сохраняется)
# - Автоматически происходит logout

Responses:
401 Unauthorized - Токен невалиден
```

#### Выход из системы (Logout)

```bash
POST /api/auth/logout
Authorization: Bearer {access_token}

Response (200 OK):
{
  "message": "Successfully logged out"
}
```

---

### 🛡️ Admin RBAC API (Только для администраторов)

#### Список всех ролей

```bash
GET /api/admin/roles
Authorization: Bearer {admin_token}

Response (200 OK):
[
  {
    "id": 1,
    "name": "admin",
    "description": "Administrator with full access",
    "created_at": "2024-01-01T00:00:00Z"
  },
  {
    "id": 2,
    "name": "manager",
    "description": "Manager with limited access",
    "created_at": "2024-01-01T00:00:00Z"
  },
  {
    "id": 3,
    "name": "user",
    "description": "Regular user",
    "created_at": "2024-01-01T00:00:00Z"
  }
]

Responses:
401 Unauthorized - Нет токена
403 Forbidden - Не администратор
```

#### Список всех правил доступа

```bash
GET /api/admin/rules
Authorization: Bearer {admin_token}

Response (200 OK):
[
  {
    "id": 1,
    "role_id": 2,
    "element_id": 1,
    "read_permission": true,
    "read_all_permission": false,
    "create_permission": true,
    "update_permission": true,
    "update_all_permission": false,
    "delete_permission": false,
    "delete_all_permission": false
  },
  ...
]

Responses:
403 Forbidden - Не администратор
```

#### Создание новой роли

```bash
POST /api/admin/roles
Authorization: Bearer {admin_token}

Body (JSON):
{
  "name": "editor",
  "description": "Editor with content management access"
}

Response (201 Created):
{
  "id": 4,
  "name": "editor",
  "description": "Editor with content management access",
  "created_at": "2024-02-01T12:00:00Z"
}

Responses:
403 Forbidden - Не администратор
400 Bad Request - Роль с таким именем уже существует
```

#### Обновление роли

```bash
PUT /api/admin/roles/{role_id}
Authorization: Bearer {admin_token}

Body (JSON):
{
  "name": "super_editor",
  "description": "Updated description"
}

Response (200 OK):
{
  "id": 4,
  "name": "super_editor",
  "description": "Updated description",
  "created_at": "2024-02-01T12:00:00Z"
}

Responses:
403 Forbidden - Не администратор
404 Not Found - Роль не найдена
```

#### Удаление роли

```bash
DELETE /api/admin/roles/{role_id}
Authorization: Bearer {admin_token}

Response (204 No Content)

Responses:
403 Forbidden - Не администратор
404 Not Found - Роль не найдена
400 Bad Request - Нельзя удалить роль, если её используют пользователи
```

---

### 📦 Mock Business Resources API

#### Товары (Items)

##### Список товаров

```bash
GET /api/items
Authorization: Bearer {token}

Query Parameters (опционально):
- skip: 0
- limit: 10

Response (200 OK):
[
  {
    "id": 1,
    "name": "Product A",
    "description": "Description of product A",
    "price": 29.99,
    "owner_id": 1,
    "created_at": "2024-01-15T10:00:00Z"
  },
  ...
]

Responses:
401 Unauthorized - Нет токена
403 Forbidden - Нет прав на чтение товаров (read_permission на ITEMS)
```

##### Создание товара

```bash
POST /api/items
Authorization: Bearer {token}

Body (JSON):
{
  "name": "New Product",
  "description": "Product description",
  "price": 49.99
}

Response (201 Created):
{
  "id": 5,
  "name": "New Product",
  "description": "Product description",
  "price": 49.99,
  "owner_id": 1,
  "created_at": "2024-02-01T12:30:00Z"
}

Responses:
401 Unauthorized - Нет токена
403 Forbidden - Нет прав на создание товаров (create_permission на ITEMS)
```

##### Обновление товара

```bash
PUT /api/items/{item_id}
Authorization: Bearer {token}

Body (JSON):
{
  "name": "Updated Product",
  "description": "Updated description",
  "price": 39.99
}

Response (200 OK):
{
  "id": 5,
  "name": "Updated Product",
  "description": "Updated description",
  "price": 39.99,
  "owner_id": 1,
  "created_at": "2024-02-01T12:30:00Z"
}

Responses:
401 Unauthorized - Нет токена
403 Forbidden:
  - Нет прав на редактирование своих товаров (update_permission)
  - Нет прав на редактирование всех товаров (update_all_permission)
  - Пытаешься редактировать товар другого пользователя без update_all_permission
```

##### Удаление товара

```bash
DELETE /api/items/{item_id}
Authorization: Bearer {token}

Response (204 No Content)

Responses:
401 Unauthorized - Нет токена
403 Forbidden:
  - Нет прав на удаление своих товаров (delete_permission)
  - Нет прав на удаление всех товаров (delete_all_permission)
  - Пытаешься удалить товар другого пользователя без delete_all_permission
```

#### Заказы (Orders)

Структура точно такая же, как для товаров, но с endpoints `/api/orders`.

---

## 🔑 HTTP Status Codes

| Код | Значение | Когда используется |
|-----|----------|-------------------|
| **200** | OK | Успешный запрос |
| **201** | Created | Ресурс создан успешно |
| **204** | No Content | Успешный запрос без контента в ответе |
| **400** | Bad Request | Ошибка в запросе (валидация) |
| **401** | Unauthorized | **Без токена или невалиден** |
| **403** | Forbidden | **Токен валиден, но нет прав** |
| **404** | Not Found | Ресурс не найден |
| **500** | Server Error | Ошибка сервера |

---

## 🧪 Пример тестирования вручную

### 1. Регистрация

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "password": "password123",
    "password_repeat": "password123"
  }'
```

### 2. Вход

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "password123"
  }'

# Сохрани access_token из ответа
```

### 3. Получение профиля

```bash
curl -X GET "http://localhost:8000/api/auth/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 4. Попытка получить товары (проверка прав)

```bash
curl -X GET "http://localhost:8000/api/items" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# Если нет прав: 403 Forbidden
# Если есть права: 200 OK с списком товаров
```

---

## 💾 Тестовые данные (Fixtures)

В `scripts/seed_database.py` можно найти или создать скрипт для заполнения БД тестовыми данными:

```python
# Примерные тестовые роли:
- admin (полный доступ ко всем ресурсам)
- manager (может управлять товарами и заказами, но не пользователями)
- user (может смотреть свои товары и заказы)
- guest (только чтение)

# Примерные тестовые элементы (resources):
- users (управление пользователями)
- items (товары)
- orders (заказы)
- rules (сами правила доступа)
```

Команда для заполнения:
```bash
python scripts/seed_database.py
```

---

## 📁 Структура проекта

```
test-task-effective-mobile-python/
├── app/
│   ├── __init__.py
│   ├── main.py                          # FastAPI app
│   ├── api/
│   │   ├── __init__.py
│   │   ├── deps.py                      # Shared dependencies
│   │   └── endpoints/
│   │       ├── __init__.py
│   │       ├── auth.py                  # Аутентификация
│   │       ├── roles.py                 # Admin: управление ролями
│   │       ├── rules.py                 # Admin: управление правами
│   │       ├── items.py                 # Mock: товары
│   │       ├── orders.py                # Mock: заказы
│   │       └── users.py                 # Admin: управление пользователями
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py                      # User модель
│   │   ├── role.py                      # Role модель
│   │   ├── element.py                   # RuleElement модель
│   │   ├── rule.py                      # AccessRule модель
│   │   └── session.py                   # UserSession модель (опционально)
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── user.py                      # Pydantic schemas для user
│   │   ├── role.py                      # Pydantic schemas для role
│   │   ├── item.py                      # Pydantic schemas для item
│   │   ├── order.py                     # Pydantic schemas для order
│   │   └── token.py                     # JWT token schema
│   ├── services/
│   │   ├── __init__.py
│   │   ├── user.py                      # Бизнесс-логика пользователей
│   │   ├── authorization.py             # Проверка прав доступа
│   │   └── mock_resources.py            # Mock данные для товаров/заказов
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py                    # Settings из .env
│   │   ├── database.py                  # SQLAlchemy setup
│   │   └── security.py                  # bcrypt, JWT utilities
│   └── db/
│       └── migrations/                  # Alembic миграции
├── tests/
│   ├── __init__.py
│   └── test_auth.py                     # Примеры тестов
├── alembic/                             # Alembic конфигурация
│   ├── env.py
│   ├── script.py.mako
│   └── versions/                        # Миграции БД
├── .env.example                         # Пример переменных окружения
├── .gitignore
├── docker-compose.yml                   # PostgreSQL контейнер
├── Dockerfile                           # FastAPI контейнер
├── requirements.txt                     # Python зависимости
└── README.md                            # Этот файл
```

---

## 🔑 Ключевые концепции

### Аутентификация vs Авторизация

| Аутентификация | Авторизация |
|---|---|
| **"Кто ты?"** | **"Что ты можешь делать?"** |
| Проверка пароля | Проверка прав доступа |
| JWT токен | AccessRule в БД |
| Статус 401 | Статус 403 |
| `POST /login` | `GET /api/items` (с проверкой) |

### JWT Token

```
Header.Payload.Signature

Пример:
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.
eyJ1c2VyX2lkIjogMSwgImV4cCI6IDE2NzI2NzAwMDB9.
SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c

Payload содержит:
{
  "user_id": 1,
  "exp": 1672670000  # Время истечения (30 мин от выдачи)
}
```

### Password Hashing (bcrypt)

```
Пароль пользователя: "mysecurepassword"
                          ↓
                  [bcrypt hash function]
                          ↓
Сохраняется в БД: $2b$12$R5nVdEKMczxkGLu2vxhGLuZRiJKJDy.2n5aVbVs8fZ...

При логине:
1. Пользователь вводит пароль: "mysecurepassword"
2. bcrypt сравнивает с сохранённым хешем
3. Если совпадает → токен выдан
4. Если не совпадает → 401 Unauthorized
```

### Role-Based Access Control (RBAC)

```
Пользователь (user_id=5) с ролью "manager"
                        ↓
        Таблица roles: manager (id=2)
                        ↓
        Таблица access_rules:
        role_id=2, element_id=1 (items), read_permission=true, create_permission=true
                        ↓
        Пользователь может: читать и создавать товары
        Пользователь не может: удалять все товары, редактировать все товары
```

---

## 🔒 Безопасность

### Важные меры безопасности в проекте:

1. **Password Hashing**: Все пароли хешируются bcrypt перед сохранением
2. **JWT Token**: Токены подписаны SECRET_KEY и имеют срок действия (30 мин)
3. **HTTPS in Production**: Обязательно использовать HTTPS при развёртывании
4. **CORS**: Настроена защита от cross-origin запросов
5. **SQL Injection**: SQLAlchemy использует параметризованные запросы
6. **Role-based Access**: Не полагаемся на frontend для проверки прав

### Что нужно изменить перед production:

```env
# ❌ CURRENT (.env.example)
SECRET_KEY=change_me_in_production
DEBUG=True

# ✅ PRODUCTION (.env)
SECRET_KEY=very_long_random_string_at_least_32_chars
DEBUG=False

# В docker-compose.yml или .env
DATABASE_URL=postgresql://secureuser:securepassword@postgres:5432/rbac_db
POSTGRES_USER=secureuser
POSTGRES_PASSWORD=securepassword
```

---

## 🧪 Тестирование через Swagger UI (Пошагово)

### Шаг 1: Запуск приложения
```bash
uvicorn app.main:app --reload
```

### Шаг 2: Открыть Swagger
Перейди на [http://localhost:8000/docs](http://localhost:8000/docs)

### Шаг 3: Регистрация
1. Найди endpoint `POST /api/auth/register`
2. Нажми "Try it out"
3. Заполни поля:
   ```json
   {
     "first_name": "John",
     "last_name": "Doe",
     "email": "john@example.com",
     "password": "password123",
     "password_repeat": "password123"
   }
   ```
4. Нажми "Execute"

### Шаг 4: Логин
1. Найди endpoint `POST /api/auth/login`
2. Нажми "Try it out"
3. Заполни поля:
   ```json
   {
     "email": "john@example.com",
     "password": "password123"
   }
   ```
4. Нажми "Execute"
5. **Скопируй значение `access_token` из ответа**

### Шаг 5: Авторизация в Swagger
1. Нажми зелёную кнопку "Authorize" в правом верхнем углу
2. В поле "value" вставь: `Bearer YOUR_ACCESS_TOKEN`
3. Нажми "Authorize"

### Шаг 6: Тестирование защищённых endpoints
1. Попробуй `GET /api/auth/me` - должна выдать твой профиль (200)
2. Попробуй `GET /api/items` - может быть 403 если нет прав
3. Обнови профиль `PUT /api/auth/me`
4. Удали аккаунт `DELETE /api/auth/me`

---

## 📞 Troubleshooting

### Ошибка: `connection refused` при подключении к БД

```bash
# Проверь, что PostgreSQL запущен
docker-compose up -d

# Или убедись, что PostgreSQL установлен и запущен локально
psql -U postgres -d rbac_db
```

### Ошибка: `No module named 'app'`

```bash
# Убедись, что находишься в корневой папке проекта
cd test-task-effective-mobile-python

# И виртуальное окружение активировано
source venv/bin/activate
```

### Ошибка: `JWT token invalid`

- Токен истёк (более 30 минут назад) → заново пройди логин
- Ты изменил SECRET_KEY в .env → все старые токены невалидны
- Неправильный формат: используй `Bearer {token}` с пробелом

### Ошибка: `sqlalchemy.exc.IntegrityError`

- Email уже зарегистрирован → используй другой email
- Role с таким именем уже существует → используй другое имя

---

## 📝 Дополнительные ресурсы

- [FastAPI Документация](https://fastapi.tiangolo.com/)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org/en/20/)
- [Alembic Миграции](https://alembic.sqlalchemy.org/)
- [JWT (JSON Web Tokens)](https://jwt.io/)
- [bcrypt](https://github.com/pyca/bcrypt)
- [PostgreSQL](https://www.postgresql.org/)

---

## ✅ Требования задания: Checklist

- ✅ **Аутентификация**: Регистрация, логин, логаут, обновление профиля, удаление аккаунта
- ✅ **Авторизация**: Custom RBAC система с ролями, правилами, элементами
- ✅ **JWT токены**: Использование для идентификации пользователя после логина
- ✅ **bcrypt**: Хеширование паролей для безопасного хранения
- ✅ **Граничные случаи**: 401 (нет токена), 403 (нет прав доступа)
- ✅ **Admin API**: Управление ролями и правами доступа (только для администраторов)
- ✅ **Mock Resources**: Вымышленные объекты (товары, заказы) с проверкой прав
- ✅ **PostgreSQL + SQLAlchemy**: ORM и миграции (Alembic)
- ✅ **Schema описание**: Полное описание RBAC структуры в README

---

## 📄 Лицензия

This project is provided for educational purposes.

---

**Автор**: Тестовое задание для Effective Mobile (2024)  
**Дата создания**: 2024-02-01  
**Версия**: 1.0.0
