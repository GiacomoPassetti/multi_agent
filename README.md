# OAuth2 Login System

A complete OAuth2 authentication system built with FastAPI, supporting password-based authentication and social login via Google and GitHub.

## Features

- **Password Flow**: Traditional username/password authentication with JWT tokens
- **OAuth2 Social Login**: Google and GitHub authentication
- **User Registration**: Create new accounts with email and password
- **JWT Token Authentication**: Secure token-based authentication
- **User Management**: Get current user information
- **In-Memory Database**: Simple storage for development (easily replaceable with real database)

## Project Structure

```
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration settings
│   ├── database.py          # In-memory database
│   ├── models.py            # Pydantic models
│   └── auth/
│       ├── __init__.py
│       ├── router.py        # Authentication routes
│       ├── oauth2.py        # OAuth2 configuration
│       └── utils.py         # JWT and password utilities
├── tests/
│   ├── __init__.py
│   └── test_auth.py         # Authentication tests
├── requirements.txt         # Python dependencies
├── .env.example            # Example environment variables
└── README.md               # This file
```

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create a `.env` file based on `.env.example`:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```env
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GITHUB_CLIENT_ID=your-github-client-id
GITHUB_CLIENT_SECRET=your-github-client-secret
OAUTH2_REDIRECT_URI=http://localhost:8000/auth/callback
```

**Important**: Generate a secure SECRET_KEY for production:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 3. Run the Application

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### 4. Access API Documentation

Open your browser and navigate to:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### Public Endpoints

#### Root
- **GET** `/` - Welcome message and documentation link

#### Authentication

- **POST** `/auth/register` - Register a new user
  ```json
  {
    "email": "user@example.com",
    "password": "securepassword",
    "full_name": "John Doe"
  }
  ```
  Returns: `{ "access_token": "...", "token_type": "bearer" }`

- **POST** `/auth/token` - Login with username/password (OAuth2 Password Flow)
  - Form data: `username` and `password`
  - Returns: `{ "access_token": "...", "token_type": "bearer" }`

- **GET** `/auth/login/google` - Redirect to Google OAuth2 login

- **GET** `/auth/login/github` - Redirect to GitHub OAuth2 login

- **GET** `/auth/callback` - OAuth2 callback handler
  - Query params: `code`, `state`

### Protected Endpoints (Require Authentication)

- **GET** `/auth/me` - Get current user information
  - Header: `Authorization: Bearer <token>`
  - Returns user profile

## OAuth2 Flows Supported

### 1. Password Flow (Username/Password)

This is the traditional login flow:

1. User registers via `/auth/register`
2. User logs in via `/auth/token` with email and password
3. Server returns JWT access token
4. Client includes token in `Authorization: Bearer <token>` header for protected routes

### 2. Authorization Code Flow (Google/GitHub)

This is the social login flow:

1. Client redirects to `/auth/login/google` or `/auth/login/github`
2. User authenticates with the provider
3. Provider redirects to `/auth/callback?code=...&state=...`
4. Server exchanges code for user info
5. Server creates or updates user account
6. Server returns JWT access token

## Testing

Run the test suite:

```bash
pytest tests/ -v
```

Run tests with coverage:

```bash
pytest tests/ --cov=app --cov-report=html
```

## OAuth2 Provider Setup

### Google OAuth2

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable Google+ API
4. Create OAuth2 credentials (OAuth client ID)
5. Add authorized redirect URI: `http://localhost:8000/auth/callback`
6. Copy Client ID and Client Secret to `.env`

### GitHub OAuth2

1. Go to [GitHub Developer Settings](https://github.com/settings/developers)
2. Create a new OAuth App
3. Set Authorization callback URL: `http://localhost:8000/auth/callback`
4. Copy Client ID and Client Secret to `.env`

## Security Considerations

### Production Deployment

1. **SECRET_KEY**: Use a strong, randomly generated secret key
2. **HTTPS**: Always use HTTPS in production
3. **Database**: Replace in-memory database with a real database (PostgreSQL, MySQL, etc.)
4. **Password Policy**: Implement password complexity requirements
5. **Rate Limiting**: Add rate limiting to prevent brute force attacks
6. **CORS**: Configure CORS properly for your frontend domain
7. **Token Expiration**: Adjust token expiration based on security requirements
8. **Refresh Tokens**: Implement refresh token rotation for better security

### Current Security Features

- ✅ Password hashing with bcrypt
- ✅ JWT token-based authentication
- ✅ Token expiration
- ✅ OAuth2 standard flows
- ✅ Email validation
- ✅ Protected endpoints

## Development

### Running in Development Mode

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Project Dependencies

- **FastAPI**: Modern web framework for building APIs
- **Uvicorn**: ASGI server
- **python-jose**: JWT token handling
- **passlib**: Password hashing
- **httpx**: HTTP client for OAuth2 providers
- **pydantic**: Data validation
- **pytest**: Testing framework

## License

This project is provided as-is for educational and development purposes.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues and questions, please open an issue on the repository.
