# Quick Start Guide - Multi-User Authentication System

This guide will help you get the authenticated trading platform up and running.

## What's New

✅ **Google OAuth Login** - Secure authentication with Google
✅ **User-Specific Data** - Each user has their own strategies and backtests
✅ **Database Storage** - All data stored in SQLite with user isolation
✅ **Protected Routes** - Automatic login redirect for unauthenticated users
✅ **Session Management** - 7-day session tokens with auto-validation

## Prerequisites

- Python 3.8+
- Node.js 16+
- Google Cloud account (for OAuth)

## Step 1: Get Google OAuth Credentials

1. **Go to Google Cloud Console**
   - Visit: https://console.cloud.google.com/

2. **Create or Select Project**
   - Click "Select a project" → "New Project"
   - Name it "Algo Bot Trading"

3. **Enable Google+ API**
   - Go to "APIs & Services" → "Library"
   - Search for "Google+ API"
   - Click "Enable"

4. **Create OAuth Credentials**
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "OAuth client ID"
   - Choose "Web application"
   - Name: "Algo Bot Web Client"

5. **Configure URLs**
   - Authorized JavaScript origins:
     ```
     http://localhost:5173
     http://localhost:3000
     ```
   - Authorized redirect URIs:
     ```
     http://localhost:5173
     http://localhost:3000
     ```

6. **Copy Credentials**
   - You'll get a **Client ID** (looks like: xxx.apps.googleusercontent.com)
   - Copy the **Client Secret** as well

## Step 2: Backend Setup

```bash
# Navigate to backend directory
cd stock-discovery-service

# Install Python dependencies (if not already installed)
pip3 install -r requirements.txt

# Create .env file
cat > .env << EOF
# Google OAuth
GOOGLE_CLIENT_ID=your-client-id-here.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-secret-here

# Auth API
AUTH_API_HOST=0.0.0.0
AUTH_API_PORT=8005

# Other APIs (if not already configured)
API_HOST=0.0.0.0
API_PORT=8002
LOG_LEVEL=INFO
EOF

# Start the authentication API
python3 auth_api.py
```

The auth API will:
- Start on http://localhost:8005
- Create `database/auth.db` automatically
- Initialize all tables

## Step 3: Frontend Setup

```bash
# Navigate to frontend directory
cd web-ui

# Create .env file
cat > .env << EOF
VITE_GOOGLE_CLIENT_ID=your-client-id-here.apps.googleusercontent.com
VITE_AUTH_API_URL=http://localhost:8005
VITE_STOCK_API_URL=http://localhost:8002
VITE_AI_API_URL=http://localhost:8001
VITE_HFT_API_URL=http://localhost:8003
VITE_OPTIONS_API_URL=http://localhost:8004
EOF

# Install dependencies (if not already done)
npm install

# Start development server
npm run dev
```

## Step 4: Start All Services

You need to start all backend services. In separate terminals:

```bash
# Terminal 1: Stock Discovery API (Port 8002)
cd stock-discovery-service
python3 api_server.py

# Terminal 2: Options API (Port 8004)
cd stock-discovery-service
python3 options_api.py

# Terminal 3: Authentication API (Port 8005)
cd stock-discovery-service
python3 auth_api.py

# Terminal 4: HFT Server (Port 8003)
cd .. # Back to root
# Start your C++ HFT server

# Terminal 5: Frontend (Port 5173)
cd web-ui
npm run dev
```

## Step 5: Test the System

1. **Open browser**: http://localhost:5173
2. **You should see**: Login page
3. **Click**: "Sign in with Google"
4. **Select**: Your Google account
5. **You're redirected**: To dashboard
6. **Check header**: Your profile picture should appear

## Usage

### Creating Strategies

1. Go to **Strategies** page
2. Click **"Create Strategy"**
3. Fill in details:
   - Strategy Type: Equity or Options
   - Symbol, indicators, conditions
4. Click **"Save Strategy"**
5. Strategy is saved to database with your user ID

### Viewing Strategies

- Only YOUR strategies are visible
- Other users cannot see your strategies
- Strategies persist across login sessions

### Running Backtests

1. Go to **Backtest** page
2. Select your strategy
3. Choose date range
4. Click **"Run Backtest"**
5. Results are saved to database

### Logging Out

- Click your profile picture → **Logout**
- Session is terminated
- You're redirected to login page

## Troubleshooting

### Error: "Google Client ID not configured"

**Solution**: Check that VITE_GOOGLE_CLIENT_ID is set in `web-ui/.env`

```bash
cd web-ui
cat .env
# Should show: VITE_GOOGLE_CLIENT_ID=xxx.apps.googleusercontent.com
```

### Error: "redirect_uri_mismatch"

**Solution**: Add the exact URL to Google Cloud Console:
1. Go to Google Cloud Console → Credentials
2. Edit your OAuth client
3. Add `http://localhost:5173` to authorized origins

### Error: "Invalid Google token"

**Solution**:
1. Check that GOOGLE_CLIENT_ID matches in frontend and backend
2. Verify the client ID in both .env files
3. Make sure you're using the same Google account

### Error: "CORS policy blocked"

**Solution**: Auth API should have CORS enabled for all origins (it does by default)

### Error: "Failed to fetch strategies"

**Solution**:
1. Check auth API is running: http://localhost:8005/health
2. Check browser console for errors
3. Verify session token is stored in localStorage
4. Try logging out and back in

### Error: Database errors

**Solution**: Delete and recreate database
```bash
cd stock-discovery-service/database
rm auth.db
cd ..
python3 auth_api.py  # Will recreate DB
```

## Features Overview

### Authentication
- ✅ Google OAuth 2.0
- ✅ Session-based auth with 7-day expiry
- ✅ Auto-login on page refresh
- ✅ Secure token storage

### User Management
- ✅ User profile with Google picture
- ✅ User-specific data isolation
- ✅ Session validation on every request
- ✅ Logout with session cleanup

### Strategy Management
- ✅ Create/Read/Update/Delete strategies
- ✅ Equity and Options strategy support
- ✅ Database-backed with localStorage fallback
- ✅ User ownership enforcement

### Backtest Management
- ✅ Save backtest results per user
- ✅ Link backtests to strategies
- ✅ Historical backtest data

## API Endpoints Reference

### Authentication (Port 8005)

```bash
# Login with Google
POST http://localhost:8005/auth/google
Body: {"token": "google-id-token"}

# Get current user
GET http://localhost:8005/auth/me
Headers: Authorization: Bearer session-token

# Logout
POST http://localhost:8005/auth/logout
Headers: Authorization: Bearer session-token
```

### Strategies (Port 8005, Protected)

```bash
# Get all user strategies
GET http://localhost:8005/strategies
Headers: Authorization: Bearer session-token

# Get strategy by ID
GET http://localhost:8005/strategies/{id}
Headers: Authorization: Bearer session-token

# Create strategy
POST http://localhost:8005/strategies
Headers: Authorization: Bearer session-token
Body: {strategy data}

# Update strategy
PUT http://localhost:8005/strategies/{id}
Headers: Authorization: Bearer session-token
Body: {updated strategy data}

# Delete strategy
DELETE http://localhost:8005/strategies/{id}
Headers: Authorization: Bearer session-token
```

## Development Tips

### Disable Authentication (for testing)

In `web-ui/src/services/strategyService.js`:
```javascript
const USE_API = false; // Use localStorage instead of API
```

### Clear Session

Open browser console:
```javascript
localStorage.removeItem('sessionToken');
localStorage.removeItem('user');
location.reload();
```

### View Database

```bash
cd stock-discovery-service/database
sqlite3 auth.db

# View users
SELECT * FROM users;

# View strategies
SELECT id, name, user_id, symbol FROM user_strategies;

# Exit
.quit
```

### Test API Directly

```bash
# Login (requires real Google token from browser)
curl -X POST http://localhost:8005/auth/google \
  -H "Content-Type: application/json" \
  -d '{"token": "google-id-token-here"}'

# Get strategies (use token from login response)
curl -X GET http://localhost:8005/strategies \
  -H "Authorization: Bearer your-session-token"
```

## Production Deployment

### Security Checklist

- [ ] Use HTTPS only
- [ ] Restrict CORS to production domain
- [ ] Add rate limiting
- [ ] Use PostgreSQL instead of SQLite
- [ ] Enable httpOnly cookies for tokens
- [ ] Add security headers
- [ ] Enable logging and monitoring
- [ ] Set up automated backups
- [ ] Use environment-specific credentials
- [ ] Add request validation

### Environment Variables (Production)

```bash
# Backend
GOOGLE_CLIENT_ID=prod-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=prod-secret
AUTH_API_HOST=0.0.0.0
AUTH_API_PORT=8005
DATABASE_URL=postgresql://user:pass@host:5432/algobot
ENABLE_CORS=false
ALLOWED_ORIGINS=https://yourdomain.com

# Frontend
VITE_GOOGLE_CLIENT_ID=prod-client-id.apps.googleusercontent.com
VITE_AUTH_API_URL=https://api.yourdomain.com
VITE_ENABLE_AUTH=true
```

## Next Steps

1. **Test with Multiple Users**: Create 2 Google accounts and verify data isolation
2. **Create Strategies**: Build a few strategies and verify they save correctly
3. **Run Backtests**: Test the backtest flow with saved strategies
4. **Customize**: Add more features like strategy sharing, comments, etc.
5. **Deploy**: Follow production deployment checklist

## Support

For issues:
1. Check browser console for errors
2. Check backend logs
3. Verify all .env files are configured
4. Try the troubleshooting steps above
5. Review `AUTHENTICATION_IMPLEMENTATION.md` for technical details

## Quick Reference

| Service | Port | URL | Purpose |
|---------|------|-----|---------|
| Frontend | 5173 | http://localhost:5173 | React UI |
| Stock Discovery | 8002 | http://localhost:8002 | Stock data API |
| HFT Server | 8003 | http://localhost:8003 | C++ trading engine |
| Options API | 8004 | http://localhost:8004 | Options data |
| Auth API | 8005 | http://localhost:8005 | Authentication |

Happy Trading! 🚀
