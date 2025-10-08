# Python Frameworks Guidelines

Best practices for Django, FastAPI, Flask, and framework-agnostic patterns for web development on Fury PaaS.

---

## 1. Django Best Practices

### Project Structure & Settings
```python
# Recommended structure: myproject/apps/, myproject/settings/, requirements/
# settings/base.py - Environment-based configuration
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
SECRET_KEY = os.getenv('SECRET_KEY')
DEBUG = False
ALLOWED_HOSTS = []

INSTALLED_APPS = [
    # Django apps
    'django.contrib.admin', 'django.contrib.auth', 'django.contrib.contenttypes',
    'django.contrib.sessions', 'django.contrib.messages', 'django.contrib.staticfiles',
    # Third party
    'rest_framework', 'corsheaders', 'celery',
    # Local apps
    'apps.users', 'apps.orders',
]

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME'), 'USER': os.getenv('DB_USER'),
        'PASSWORD': os.getenv('DB_PASSWORD'), 'HOST': os.getenv('DB_HOST', 'localhost'),
    }
}

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.IsAuthenticated'],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
}
```

### Models & Views
```python
# models.py - Clean model design
from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    USERNAME_FIELD = 'email'
    
    class Meta:
        db_table = 'users'

class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [models.Index(fields=['user', '-created_at'])]

# views.py - ViewSet patterns
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from django.db import transaction

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.is_staff:
            return User.objects.all()
        return User.objects.filter(id=self.request.user.id)
    
    @action(detail=True, methods=['post'])
    @transaction.atomic
    def create_order(self, request, pk=None):
        user = self.get_object()
        # Order creation logic
        return Response({'status': 'order created'})
```

---

## 2. FastAPI Best Practices

### Project Structure & Application
```python
# Recommended structure: app/core/, app/models/, app/schemas/, app/routers/, app/services/
# main.py - FastAPI application setup
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .core.database import get_db
from .routers import users, orders

app = FastAPI(
    title="My API",
    docs_url="/docs" if DEBUG else None,  # Disable in production
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-domain.com"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
)

app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(orders.router, prefix="/api/v1/orders", tags=["orders"])

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

### Models & Schemas
```python
# models/user.py - SQLAlchemy models
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from passlib.context import CryptContext

Base = declarative_base()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def verify_password(self, password: str) -> bool:
        return pwd_context.verify(password, self.hashed_password)

# schemas/user.py - Pydantic schemas
from pydantic import BaseModel, EmailStr, validator
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        return v

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    username: str
    created_at: datetime
    
    class Config:
        orm_mode = True

# routers/users.py - API routes
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..services.user_service import UserService

router = APIRouter()

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user_data: UserCreate, db: Session = Depends(get_db)):
    user_service = UserService(db)
    return await user_service.create_user(user_data)

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    user_service = UserService(db)
    user = await user_service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
```

---

## 3. Flask Best Practices

### Application Factory & Models
```python
# app/__init__.py - Application factory pattern
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()

def create_app(config_class=None):
    app = Flask(__name__)
    app.config.from_object(config_class or Config)
    
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    
    from .api import bp as api_bp
    app.register_blueprint(api_bp, url_prefix='/api/v1')
    return app

# models.py - Flask models
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

# api/users.py - Blueprint routes
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required

bp = Blueprint('api', __name__)

@bp.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password required'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'User already exists'}), 409
    
    user = User(email=data['email'], username=data.get('username'))
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'id': user.id, 'email': user.email}), 201
```

---

## 4. Framework-Agnostic Principles

### Service Layer & Error Handling
```python
# services/base.py - Service pattern
from abc import ABC, abstractmethod
from typing import Protocol

class DatabaseProtocol(Protocol):
    def commit(self) -> None: ...
    def rollback(self) -> None: ...

class BaseService(ABC):
    def __init__(self, db: DatabaseProtocol):
        self.db = db
    
    @abstractmethod
    def create(self, data): ...
    
    @abstractmethod
    def get(self, id): ...

# exceptions.py - Custom exceptions
class BaseAPIException(Exception):
    status_code = 500
    message = "Internal server error"

class ValidationError(BaseAPIException):
    status_code = 400
    message = "Validation error"

class NotFoundError(BaseAPIException):
    status_code = 404
    message = "Resource not found"

# config.py - Environment configuration
import os

class BaseConfig:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///app.db')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')

class DevelopmentConfig(BaseConfig):
    DEBUG = True

class ProductionConfig(BaseConfig):
    DEBUG = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
```

### Testing Patterns
```python
# Django testing
from django.test import TestCase
from rest_framework.test import APITestCase

class UserAPITest(APITestCase):
    def test_create_user_api(self):
        data = {'email': 'test@example.com', 'username': 'testuser', 'password': 'testpass123'}
        response = self.client.post('/api/users/', data)
        self.assertEqual(response.status_code, 201)

# FastAPI testing
import pytest
from fastapi.testclient import TestClient

@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client

def test_create_user(client):
    user_data = {"email": "test@example.com", "username": "testuser", "password": "testpass123"}
    response = client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 201

# Flask testing
import unittest

class UserTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestingConfig)
        self.client = self.app.test_client()
    
    def test_create_user(self):
        response = self.client.post('/api/v1/users', 
                                  json={'email': 'test@example.com', 'password': 'testpass123'})
        self.assertEqual(response.status_code, 201)
```

---

## 5. Best Practices Summary

### Framework Selection Guide
- **Django**: Complex applications, admin interface, rapid development
- **FastAPI**: High-performance APIs, automatic documentation, modern Python features  
- **Flask**: Lightweight, microservices, maximum flexibility

### Common Patterns
- **Project Structure**: Separate concerns (models, views, services, tests)
- **Configuration**: Environment-based settings, separate dev/prod configs
- **Database**: Use ORM/ODM, migrations, proper indexing
- **Authentication**: JWT tokens, proper password hashing, role-based access
- **Validation**: Input validation, custom validators, error handling
- **Testing**: Unit tests, integration tests, test fixtures

### Anti-Patterns to Avoid
- ❌ Mixing business logic with framework code
- ❌ Not using dependency injection
- ❌ Ignoring database migrations
- ❌ Hardcoding configuration values
- ❌ Not implementing proper error handling
- ❌ Skipping authentication and authorization

---

## Cross-References
- **python-coding.md** - General Python standards
- **python-testing-suites.md** - Testing patterns
- **python-project-structure.md** - Project organization

- **python-logging.md** - Structured logging standards

- *documentation.md* – API documentation standards
- *python-logging.md* – Fury structured logging standards
