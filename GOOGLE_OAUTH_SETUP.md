# 🔐 Google OAuth Setup Guide

This guide will walk you through setting up Google OAuth for StayPricer.

## Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" → "New Project"
3. Name it "StayPricer" (or anything you like)
4. Click "Create"

## Step 2: Enable Google+ API

1. In the sidebar, go to **APIs & Services** → **Library**
2. Search for "Google+ API"
3. Click on it and press "Enable"

## Step 3: Configure OAuth Consent Screen

1. Go to **APIs & Services** → **OAuth consent screen**
2. Select **External** (unless you have a Google Workspace)
3. Click "Create"
4. Fill in the required fields:
   - **App name**: StayPricer
   - **User support email**: Your email
   - **Developer contact email**: Your email
5. Click "Save and Continue"
6. Skip "Scopes" for now (click "Save and Continue")
7. Add test users (your Google account email)
8. Click "Save and Continue"

## Step 4: Create OAuth Credentials

1. Go to **APIs & Services** → **Credentials**
2. Click "Create Credentials" → "OAuth client ID"
3. Select **Application type**: Web application
4. Name it "StayPricer Web Client"
5. Under **Authorized JavaScript origins**, add:
   ```
   http://localhost:3000
   ```
6. Under **Authorized redirect URIs**, add:
   ```
   http://localhost:3000/api/auth/callback/google
   ```
7. Click "Create"
8. **Copy your Client ID and Client Secret** - you'll need these!

## Step 5: Update Your .env File

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Add your Google OAuth credentials to `.env`:
   ```env
   GOOGLE_CLIENT_ID=your-client-id-here.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=your-client-secret-here
   
   # Generate a random secret for NextAuth (run this in terminal):
   # openssl rand -base64 32
   NEXTAUTH_SECRET=your-random-nextauth-secret-here
   ```

3. Generate secrets:
   ```bash
   # Generate NEXTAUTH_SECRET
   openssl rand -base64 32
   
   # Generate JWT_SECRET_KEY
   openssl rand -base64 32
   
   # Generate API_SECRET_KEY
   openssl rand -base64 32
   ```

## Step 6: Rebuild and Restart

```bash
# Stop containers
docker-compose down

# Rebuild with new environment variables
docker-compose up --build
```

## Step 7: Test It Out!

1. Go to http://localhost:3000
2. Click "Sign in with Google"
3. Select your Google account
4. You should be redirected back to the app, now logged in!

## For Production

When deploying to production, make sure to:

1. Update the **OAuth consent screen** to verified status
2. Add your production domain to **Authorized JavaScript origins**:
   ```
   https://yourdomain.com
   ```
3. Add your production callback to **Authorized redirect URIs**:
   ```
   https://yourdomain.com/api/auth/callback/google
   ```
4. Update your production `.env`:
   ```env
   NEXTAUTH_URL=https://yourdomain.com
   CORS_ORIGINS=https://yourdomain.com
   ```

## Troubleshooting

### "redirect_uri_mismatch" Error
- Make sure the redirect URI in Google Console exactly matches: `http://localhost:3000/api/auth/callback/google`
- No trailing slashes!

### "Access blocked" Error
- Make sure you added yourself as a test user in the OAuth consent screen
- If the app is in "Testing" mode, only test users can sign in

### Can't Sign In
- Check browser console for errors
- Verify `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` are correct in `.env`
- Make sure `NEXTAUTH_SECRET` is set

## Need Help?

- [NextAuth.js Google Provider Docs](https://next-auth.js.org/providers/google)
- [Google OAuth Documentation](https://developers.google.com/identity/protocols/oauth2)

