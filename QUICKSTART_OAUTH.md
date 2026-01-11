# 🚀 Quick Start Guide - Google OAuth Setup

## Step-by-Step Setup (5 minutes)

### 1. Get Google OAuth Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Go to **APIs & Services** → **OAuth consent screen**
   - Choose "External"
   - Fill in app name: "StayPricer"
   - Add your email
   - Add test users (your email)
   - Save

4. Go to **APIs & Services** → **Credentials**
   - Click "Create Credentials" → "OAuth client ID"
   - Application type: **Web application**
   - Name: "StayPricer Web"
   - Authorized JavaScript origins: `http://localhost:3000`
   - Authorized redirect URIs: `http://localhost:3000/api/auth/callback/google`
   - Click "Create"
   - **Copy your Client ID and Client Secret**

### 2. Update Environment Variables

```bash
cd /Users/mahammadhajiyev/Documents/Coding/price-pilot

# Copy the example env file if you haven't already
cp .env.example .env

# Edit .env and add your Google credentials
nano .env  # or use your favorite editor
```

Add these lines to `.env`:

```env
# Google OAuth (REQUIRED)
GOOGLE_CLIENT_ID=your-client-id-here.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret-here

# Generate secrets (run these commands):
# openssl rand -base64 32
NEXTAUTH_SECRET=paste-generated-secret-here
JWT_SECRET_KEY=paste-generated-secret-here
API_SECRET_KEY=paste-generated-secret-here
```

### 3. Generate Secrets

```bash
# Generate three random secrets
echo "NEXTAUTH_SECRET=$(openssl rand -base64 32)"
echo "JWT_SECRET_KEY=$(openssl rand -base64 32)"
echo "API_SECRET_KEY=$(openssl rand -base64 32)"

# Copy the output and paste into your .env file
```

### 4. Restart the Application

```bash
docker-compose down
docker-compose up -d
```

### 5. Test It Out!

1. Open http://localhost:3000
2. Click "Sign in with Google" in the header
3. Select your Google account
4. Approve access
5. You should be redirected back and see your avatar!

---

## ✅ What's Working

- ✅ All containers running (postgres, api, web)
- ✅ Database migration applied (OAuth fields added)
- ✅ Backend API healthy at http://localhost:8000
- ✅ Frontend running at http://localhost:3000
- ✅ Sign-in button visible on landing page
- ✅ User menu appears after login
- ✅ Airbnb CSV support working

---

## 🎯 Quick Test

Without Google OAuth configured (guest mode):
```bash
# Upload a sample CSV
curl -X POST http://localhost:3000/api/v1/analyze \
  -F "file=@/Users/mahammadhajiyev/Desktop/sample_airbnb.csv"
```

With Google OAuth configured:
1. Sign in with Google at http://localhost:3000
2. Go to http://localhost:3000/app
3. Upload `sample_airbnb.csv` from your Desktop
4. See pricing recommendations!

---

## 📁 Sample Files Available

On your Desktop:
- `sample_airbnb.csv` - Airbnb export format (16 bookings)
- `sample_daily.csv` - Daily occupancy format
- `sample_booking.csv` - Per-booking format

All three formats work automatically!

---

## 🆘 Troubleshooting

### "redirect_uri_mismatch" error
Make sure the redirect URI in Google Console is exactly:
```
http://localhost:3000/api/auth/callback/google
```

### Can't see sign-in button
- Clear browser cache
- Check browser console for errors
- Verify containers are running: `docker-compose ps`

### "Invalid client" error
- Double-check `GOOGLE_CLIENT_ID` in `.env`
- Make sure there are no extra spaces or quotes
- Restart containers after changing `.env`

---

## 📚 Full Documentation

- **GOOGLE_OAUTH_SETUP.md** - Detailed Google OAuth setup
- **OAUTH_IMPLEMENTATION.md** - Technical implementation details
- **README.md** - Full project documentation

---

## 🎉 You're All Set!

Your StayPricer app now has:
- ✅ Google OAuth login
- ✅ Airbnb CSV support
- ✅ AI-powered pricing analysis
- ✅ Beautiful UI with Tailwind CSS
- ✅ Subscription management (Stripe)

**Enjoy your AI-powered Airbnb pricing tool!** 🚀

