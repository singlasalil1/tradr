# Authentication Setup Guide

This guide explains how to set up Google OAuth authentication for the trading platform.

## Prerequisites

- Google Cloud Platform account
- Python 3.8+ with pip
- Node.js 16+ and npm (for frontend)

## Backend Setup

### 1. Install Required Packages

```bash
cd stock-discovery-service
pip3 install -r requirements.txt
```

### 2. Google Cloud Console Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Google+ API:
   - Navigate to "APIs & Services" > "Library"
   - Search for "Google+ API"
   - Click "Enable"

4. Create OAuth 2.0 Credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Choose "Web application"
   - Add authorized JavaScript origins:
     - `http://localhost:5173` (dev)
     - `http://localhost:3000` (prod)
   - Add authorized redirect URIs:
     - `http://localhost:5173` (dev)
     - `http://localhost:3000` (prod)
   - Click "Create"
   - Copy the **Client ID** and **Client Secret**

### 3. Configure Environment Variables

Create or update `.env` file in `stock-discovery-service/`:

```bash
# Authentication API
AUTH_API_HOST=0.0.0.0
AUTH_API_PORT=8005

# Google OAuth
GOOGLE_CLIENT_ID=your-client-id-here.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret-here

# Other existing configs...
```

### 4. Initialize Authentication Database

The database will be automatically initialized when you start the auth API server.

### 5. Start Authentication API Server

```bash
cd stock-discovery-service
python3 auth_api.py
```

The server will start on http://localhost:8005

## API Endpoints

### Authentication Endpoints

- `POST /auth/google` - Authenticate with Google token
- `POST /auth/logout` - Logout user
- `GET /auth/me` - Get current user info

### Strategy Endpoints (Protected)

- `POST /strategies` - Create strategy
- `GET /strategies` - Get all user strategies
- `GET /strategies/{id}` - Get specific strategy
- `PUT /strategies/{id}` - Update strategy
- `DELETE /strategies/{id}` - Delete strategy

### Backtest Endpoints (Protected)

- `POST /backtests` - Save backtest result
- `GET /backtests` - Get user backtests

## Frontend Setup

### 1. Install Google Sign-In Library

```bash
cd web-ui
npm install @react-oauth/google
```

### 2. Update Environment Variables

Create `.env` file in `web-ui/`:

```bash
VITE_GOOGLE_CLIENT_ID=your-client-id-here.apps.googleusercontent.com
VITE_AUTH_API_URL=http://localhost:8005
```

### 3. Wrap App with Google OAuth Provider

See implementation in the frontend setup section.

## Testing Authentication

### 1. Test Google OAuth Flow

```bash
curl -X POST http://localhost:8005/auth/google \
  -H "Content-Type: application/json" \
  -d '{"token": "your-google-id-token"}'
```

Response:
```json
{
  "success": true,
  "session_token": "uuid-token",
  "user": {
    "id": "user-id",
    "email": "user@example.com",
    "name": "User Name",
    "picture": "https://..."
  }
}
```

### 2. Test Protected Endpoint

```bash
curl -X GET http://localhost:8005/strategies \
  -H "Authorization: Bearer your-session-token"
```

## Security Considerations

1. **HTTPS in Production**: Always use HTTPS in production
2. **Secure Token Storage**: Store session tokens in httpOnly cookies
3. **Token Expiration**: Session tokens expire after 7 days
4. **CORS Configuration**: Update CORS origins for production
5. **Environment Variables**: Never commit `.env` files to git

## Database Schema

### Users Table
- `id`: UUID primary key
- `email`: User email (unique)
- `name`: User display name
- `picture`: Profile picture URL
- `google_id`: Google OAuth user ID (unique)
- `created_at`: Account creation timestamp
- `last_login`: Last login timestamp
- `is_active`: Account status

### User Strategies Table
- `id`: UUID primary key
- `user_id`: Foreign key to users
- `name`: Strategy name
- `symbol`: Trading symbol
- `strategy_type`: 'equity' or 'options'
- `entry_conditions`: JSON array
- `exit_conditions`: JSON array
- `indicators`: JSON object
- `risk_management`: JSON object
- `broker_config`: JSON object
- `options_legs`: JSON array (for options strategies)
- `underlying`: Underlying symbol (for options)
- `expiry_date`: Expiry date (for options)
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp
- `is_active`: Strategy status

### User Sessions Table
- `id`: Session token (UUID)
- `user_id`: Foreign key to users
- `expires_at`: Expiration timestamp
- `created_at`: Session creation timestamp
- `last_activity`: Last activity timestamp

### User Backtests Table
- `id`: UUID primary key
- `user_id`: Foreign key to users
- `strategy_id`: Foreign key to strategies
- `start_date`: Backtest start date
- `end_date`: Backtest end date
- `initial_capital`: Initial capital
- `results`: JSON object with metrics
- `execution_time_ms`: Execution time
- `created_at`: Creation timestamp

## Troubleshooting

### Google OAuth Errors

**Error**: "Invalid token"
- **Solution**: Ensure Google Client ID matches in frontend and backend

**Error**: "redirect_uri_mismatch"
- **Solution**: Add the exact URL to authorized redirect URIs in Google Console

### Database Errors

**Error**: "no such table: users"
- **Solution**: Delete `database/auth.db` and restart server to reinitialize

### CORS Errors

**Error**: "CORS policy blocked"
- **Solution**: Add your frontend URL to CORS allowed origins in `auth_api.py`

## Migration from localStorage

To migrate existing strategies from localStorage to database:

1. Export strategies from browser localStorage
2. Use the migration script (to be created)
3. Strategies will be associated with your user account

## Next Steps

1. Implement frontend authentication context
2. Create login page with Google Sign-In button
3. Add authentication guards to protected routes
4. Update strategy service to use authenticated API
5. Add user profile page
