# 📚 Bookly API

Bookly API is a production-ready asynchronous REST API for book management, reviews, and user tagging built with FastAPI, PostgreSQL, Redis, and Celery.

![Swagger UI Documentation](./public/Bookly-API-Swagger-UI.png)

## ✨ Features

### 🔐 Authentication & Authorization
- **JWT-based Authentication** with access and refresh tokens
- **Role-based Access Control** (Admin, Moderator, User)
- **Email Verification** with secure token-based system
- **Password Reset** functionality with email notifications
- **Token Blacklisting** for secure logout
- **Background Email Processing** using Celery

### 📖 Book Management
- **CRUD Operations** for books with detailed metadata
- **User-specific Book Collections** 
- **Search and Filter** capabilities
- **Publishing Information** tracking (author, publisher, page count, language, etc.)
- **Role-based Access**: Users see their books, Admins/Moderators see all

### ⭐ Review System
- **Book Reviews** with 1-5 star ratings
- **User-specific Reviews** with detailed text feedback
- **Review Management** (create, read, delete)
- **User Association** with review history

### 🏷️ Tagging System
- **Book Categorization** with custom tags
- **Tag Management** (create, update, delete)
- **Multi-tag Assignment** to books
- **Tag-based Organization**

### 🚀 Advanced Features
- **Async/Await** support for high performance
- **Database Migrations** with Alembic
- **Redis Integration** for caching and task queuing
- **Email Notifications** with HTML templates
- **Background Task Processing** with Celery
- **Comprehensive Error Handling** with custom exceptions
- **Request/Response Validation** with Pydantic
- **API Documentation** with Swagger UI and ReDoc
- **CORS Support** for frontend integration

## 🛠️ Tech Stack

- **Framework**: FastAPI 0.116.1
- **Database**: PostgreSQL with AsyncPG
- **ORM**: SQLModel/SQLAlchemy 2.0
- **Authentication**: JWT with python-jose
- **Caching**: Redis
- **Task Queue**: Celery
- **Email**: FastMail with HTML templates  
- **Migrations**: Alembic
- **Validation**: Pydantic v2
- **Documentation**: Swagger UI, ReDoc

## 📋 Prerequisites

- Python 3.8+
- PostgreSQL
- Redis
- SMTP Server (for email functionality)

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/iamjunaidjutt/Bookly-API.git
cd Bookly-API
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Setup
Copy the example environment file and fill in your values:

```bash
cp .env.example .env
```

```env
# Database
DATABASE_URL=postgresql+asyncpg://username:password@localhost/bookly

# JWT Configuration
JWT_SECRET=your-super-secret-key-here
JWT_ALGORITHM=HS256

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_URL=redis://localhost:6379/0

# Email Configuration
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
MAIL_FROM=your-email@gmail.com
MAIL_PORT=587
MAIL_SERVER=smtp.gmail.com
MAIL_FROM_NAME=Bookly API
MAIL_STARTTLS=true
MAIL_SSL_TLS=false
USE_CREDENTIALS=true
VALIDATE_CERTS=true

# Domain Configuration
DOMAIN=localhost:8000
```

### 4. Database Setup
```bash
# Run migrations
alembic upgrade head
```

### 5. Start the Services

#### Terminal 1: FastAPI Application
```bash
fastapi dev src
```

#### Terminal 2: Celery Worker (for background tasks)
```bash
celery -A src.celery_tasks.c_app worker -l INFO
```

#### Terminal 3: Celery Flower (optional - task monitoring)
```bash
celery -A src.celery_tasks.c_app flower
```

### 6. Access the Application
- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **Flower Dashboard**: http://localhost:5555 (if running)

## 📚 API Endpoints

### 🔐 Authentication (`/api/v1/auth`)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/signup` | User registration | ❌ |
| POST | `/login` | User login | ❌ |
| POST | `/refresh` | Refresh access token | ✅ (Refresh Token) |
| POST | `/logout` | User logout | ✅ |
| GET | `/verify/{token}` | Email verification | ❌ |
| POST | `/password-reset-request` | Request password reset | ❌ |
| POST | `/password-reset-confirm/{token}` | Confirm password reset | ❌ |

### 👥 User Management (`/api/v1/users`)

| Method | Endpoint | Description | Role Required |
|--------|----------|-------------|---------------|
| GET | `/` | Get all users | Admin |
| GET | `/{user_id}` | Get user by ID | Admin |
| PATCH | `/{user_id}` | Update user | Admin |
| DELETE | `/{user_id}` | Delete user | Admin |

### 📚 Books (`/api/v1/books`)

| Method | Endpoint | Description | Role Required |
|--------|----------|-------------|---------------|
| GET | `/` | Get books (user's books for User role) | User+ |
| POST | `/` | Create a book | User+ |
| GET | `/{book_id}` | Get book details with reviews & tags | User+ |
| PATCH | `/{book_id}` | Update book | User+ |
| DELETE | `/{book_id}` | Delete book | User+ |

### ⭐ Reviews (`/api/v1/reviews`)

| Method | Endpoint | Description | Role Required |
|--------|----------|-------------|---------------|
| GET | `/` | Get all reviews | Admin |
| GET | `/{review_id}` | Get specific review | User+ |
| POST | `/book/{book_id}` | Add review to book | User+ |
| DELETE | `/{review_id}` | Delete review | User+ |

### 🏷️ Tags (`/api/v1/tags`)

| Method | Endpoint | Description | Role Required |
|--------|----------|-------------|---------------|
| GET | `/` | Get all tags | User+ |
| POST | `/` | Create a tag | User+ |
| POST | `/book/{book_id}/tags` | Add tags to book | User+ |
| PUT | `/{tag_id}` | Update tag | User+ |
| DELETE | `/{tag_id}` | Delete tag | User+ |

## 🔒 Security Features

### Role-Based Access Control
- **Admin**: Full access to all resources
- **Moderator**: Access to books and content management
- **User**: Access to own resources only

### JWT Token System
- **Access Tokens**: Short-lived (15 minutes) for API access
- **Refresh Tokens**: Long-lived (7 days) for token renewal
- **Token Blacklisting**: Secure logout implementation

### Email Verification
- Secure token-based email verification
- HTML email templates with professional styling
- Automatic account activation flow

### Password Security
- Password hashing with secure algorithms
- Password strength validation
- Secure password reset with time-limited tokens

## 📊 Database Schema

### Core Models
- **User**: Authentication and profile information
- **Book**: Book metadata and publishing details
- **Review**: User reviews with ratings
- **Tag**: Categorization system
- **BookTag**: Many-to-many relationship for book-tag associations

### Relationships
- User → Books (One-to-Many)
- User → Reviews (One-to-Many)  
- Book → Reviews (One-to-Many)
- Book ↔ Tags (Many-to-Many through BookTag)

## 🔄 Background Tasks

### Email Processing
- Asynchronous email sending using Celery
- Queue-based processing for better performance
- Professional HTML email templates
- Delivery status tracking

### Task Monitoring
- Celery Flower integration for task monitoring
- Redis-backed task storage
- Retry mechanisms for failed tasks

## 📝 API Documentation

### Swagger UI Features
- **Interactive Documentation** with try-it-out functionality
- **Comprehensive Examples** for all request/response schemas
- **Authentication Integration** with JWT bearer tokens
- **Response Examples** with realistic data
- **Schema Validation** documentation

### Example Schemas
All API endpoints include realistic examples:
- User registration with validation rules
- Book creation with metadata
- Review submission with ratings
- Tag management operations

## 🧪 Testing

### Example API Calls

#### User Registration
```bash
curl -X POST "http://localhost:8000/api/v1/auth/signup" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "email": "johndoe@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "password": "securepassword123"
  }'
```

#### Create a Book
```bash
curl -X POST "http://localhost:8000/api/v1/books/" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "1984",
    "author": "George Orwell",
    "publisher": "Secker & Warburg",
    "published_date": "1949-06-08",
    "page_count": 328,
    "language": "English"
  }'
```

## 📈 Performance Features

### Async Operations
- Non-blocking database operations
- Concurrent request handling
- Efficient resource utilization

### Caching
- Redis integration for session management
- Token blacklist caching
- Query result caching capabilities

### Database Optimization
- Connection pooling with AsyncPG
- Efficient query patterns with SQLModel
- Database migration system

## 🛡️ Error Handling

### Custom Exception Classes
- `UserAlreadyExists`: Registration conflicts
- `InvalidCredentials`: Authentication failures
- `UserNotFound`: User lookup failures
- `BookNotFound`: Book lookup failures
- `InvalidToken`: Token validation errors
- `InvalidUUIDFormat`: UUID validation errors
- `PasswordMismatch`: Password validation errors

### Standardized Error Responses
- Consistent error message format
- HTTP status code mapping
- Detailed error descriptions
- Request validation feedback

## 🚀 Deployment

### Production Considerations
- Environment-specific configuration
- Database connection pooling
- Redis clustering for scalability
- Email service integration (SendGrid, AWS SES)
- HTTPS enforcement
- CORS configuration
- Rate limiting implementation

### Docker Support
```dockerfile
# Example Dockerfile structure
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "src:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👨‍💻 Author

**iamjunaidjutt**
- Email: info.iamjunaidjutt@gmail.com
- GitHub: [@iamjunaidjutt](https://github.com/iamjunaidjutt)

## 🙏 Acknowledgments

- FastAPI team for the excellent framework
- SQLModel for the intuitive ORM
- Celery for background task processing
- The open-source community for inspiration and tools

---

⭐ **Star this repository if you find it helpful!**