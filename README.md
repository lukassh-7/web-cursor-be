# Caret AI Chrome Extension Backend

A Django Ninja-based backend API for the Caret AI Chrome extension, providing user management, credit-based AI suggestions, and Stripe payment integration.

## Features

✅ **Authentication & User Management**
- Bearer token authentication
- Freemium user creation (no registration required)
- Full user registration/login system
- User settings management

✅ **Credit System**
- 100 free credits for new users
- Credit balance tracking
- Transaction history

✅ **Payment Integration**
- Stripe checkout sessions
- Multiple credit packages
- Webhook handling for payment verification

✅ **AI Suggestions** 
- Placeholder AI suggestion endpoint (ready for integration)
- Credit-based billing per suggestion
- Request history tracking

✅ **API Documentation**
- OpenAPI/Swagger schema
- Interactive API docs at `/api/docs/`

## Tech Stack

- **Django 4.2** with **Django Ninja** for API
- **SQLite** database (easily upgradeable to PostgreSQL)
- **Stripe** for payments
- **Pydantic** for request/response validation
- **Bearer token** authentication

## Quick Start

### 1. Setup Environment

```bash
# Clone and navigate to project
cd web-cursor-be

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Database Setup

```bash
# Run migrations
python manage.py migrate

# Create credit packages
python manage.py create_credit_packages
```

### 3. Environment Configuration

Create a `.env` file (use `.env.example` as template):

```env
# Django Configuration
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# CORS Configuration
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# Stripe Configuration (optional for testing)
STRIPE_PUBLIC_KEY=pk_test_...
STRIPE_SECRET_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...
```

### 4. Run Server

```bash
python manage.py runserver
```

The API will be available at:
- **API Base**: `http://localhost:8000/api/`
- **API Docs**: `http://localhost:8000/api/docs/`
- **OpenAPI Schema**: `http://localhost:8000/api/openapi.json`

## API Endpoints

### Authentication
- `POST /api/auth/create` - Create freemium user
- `POST /api/auth/register` - Register with email/password  
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user
- `PUT /api/auth/me` - Update user profile

### Credits & Settings
- `GET /api/auth/me/credits` - Get credit balance
- `GET /api/auth/me/settings` - Get user settings
- `PUT /api/auth/me/settings` - Update user settings

### Payments
- `GET /api/payments/packages` - List credit packages
- `POST /api/payments/sessions` - Create Stripe checkout session
- `GET /api/payments/sessions/{id}/status` - Check payment status
- `POST /api/payments/webhook` - Stripe webhook handler
- `GET /api/payments/transactions` - List credit transactions

### AI Suggestions
- `POST /api/ai/suggest` - Get AI suggestions (costs credits)
- `GET /api/ai/history` - Get suggestion history

### API Tokens
- `POST /api/auth/tokens` - Create API token
- `GET /api/auth/tokens` - List user tokens

## Sample Usage

### 1. Create a freemium user
```bash
curl -X POST http://localhost:8000/api/auth/create \
  -H "Content-Type: application/json" \
  -d '{}'
```

### 2. Get AI suggestions
```bash
curl -X POST http://localhost:8000/api/ai/suggest \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "prompt": "create a login form",
    "context": "React TypeScript component",
    "max_suggestions": 3
  }'
```

### 3. Check credit balance
```bash
curl -X GET http://localhost:8000/api/auth/me/credits \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Development Notes

- **Credit Packages**: Default packages are created with `create_credit_packages` command
- **AI Integration**: The suggestion endpoint is currently a placeholder - replace `generate_placeholder_suggestions()` with actual AI service calls
- **Stripe Testing**: Use Stripe test keys for development
- **Database**: Ready to migrate from SQLite to PostgreSQL when needed

## OpenAPI Schema

The OpenAPI schema is automatically generated and available at `/api/openapi.json` for use with code generation tools like Orval.

## Security Features

- Bearer token authentication
- CORS configuration
- Input validation with Pydantic
- SQL injection protection via Django ORM
- Stripe webhook signature verification

## Next Steps

1. **AI Integration**: Replace placeholder with actual AI service (OpenAI, Anthropic, etc.)
2. **Cloudflare Workers**: Add edge proxy for minimal latency
3. **PostgreSQL**: Migrate from SQLite for production
4. **Monitoring**: Add logging and error tracking
5. **Rate Limiting**: Implement API rate limits
6. **Admin Interface**: Customize Django admin for user management
