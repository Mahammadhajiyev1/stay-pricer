# StayPricer 🚀

An AI-powered pricing recommendation tool for Airbnb hosts. Upload your booking history CSV and get data-driven pricing recommendations with expected revenue impact.

## Features

- **🔐 Google OAuth Login**: Easy sign-in with your Google account
- **Smart Pricing Analysis**: Upload booking history and get optimized base price recommendations
- **Revenue Projections**: See expected monthly revenue impact with confidence ranges
- **Interactive Charts**: Visualize price elasticity and occupancy relationships
- **Safe Range Warnings**: Get min/max price ranges with clear explanations
- **Multiple CSV Formats**: Supports daily occupancy, per-booking, and Airbnb export formats
- **Free Trial**: 1 free analysis without payment
- **Subscription**: Unlimited analyses with Stripe integration

## Tech Stack

### Frontend

- **Next.js 14+** (App Router, TypeScript)
- **NextAuth.js** for Google OAuth authentication
- **Tailwind CSS** for styling
- **Recharts** for data visualization
- **shadcn/ui** components

### Backend

- **FastAPI** (Python 3.11+)
- **PostgreSQL** with SQLAlchemy
- **pandas**, **numpy**, **scikit-learn** for analysis
- **Alembic** for migrations
- **Stripe** for payments

### Infrastructure

- **Docker Compose** for local development
- **Dockerfiles** for production deployment

## Prerequisites

- **Node.js** 18+ and npm
- **Python** 3.11+
- **Docker** and Docker Compose
- **Google Cloud Account** (for OAuth - free)
- **Stripe Account** (test mode for development, optional)

## Quick Start

### 1. Clone and Install

```bash
git clone <your-repo>
cd price-pilot
npm install
```

### 2. Set Up Environment

```bash
cp .env.example .env
```

Edit `.env` and configure:

**Required - Google OAuth:**

- Follow the detailed guide in `GOOGLE_OAUTH_SETUP.md`
- Get your Google Client ID and Secret from Google Cloud Console
- Generate secrets: `openssl rand -base64 32`

**Optional - Stripe (for paid subscriptions):**

- Get test keys from https://dashboard.stripe.com/test/apikeys
- Create a monthly subscription product and add the price ID
- For webhooks, use Stripe CLI or webhook endpoints

### 3. Install Python Dependencies

```bash
cd apps/api
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cd ../..
```

### 4. Run with Docker (Recommended)

```bash
docker-compose up --build
```

This starts:

- PostgreSQL on `localhost:5432`
- FastAPI on `localhost:8000`
- Next.js on `localhost:3000`

Visit http://localhost:3000 to use the app!

### 5. Run Locally (Alternative)

**Terminal 1 - Database:**

```bash
docker-compose up postgres
```

**Terminal 2 - API:**

```bash
cd apps/api
source venv/bin/activate
alembic upgrade head
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 3 - Web:**

```bash
cd apps/web
npm install
npm run dev
```

## CSV Format

PricePilot accepts two formats:

### Format A: Daily Occupancy

```csv
date,price,occupied
2024-01-01,150,1
2024-01-02,150,0
2024-01-03,175,1
```

### Format B: Per-Booking

```csv
check_in,check_out,nightly_price
2024-01-01,2024-01-03,150
2024-02-15,2024-02-18,175
```

### Optional Columns

Add any of these for better analysis:

- `weekday` (Mon, Tue, etc.)
- `cleaning_fee`
- `min_nights`
- `guests`
- `city`

**Sample CSVs** are available in:

- `apps/web/public/samples/`
- `apps/api/samples/`

## How It Works

### Analysis Algorithm

1. **Data Cleaning**: Removes outliers and invalid entries
2. **Feature Engineering**: Extracts day-of-week, seasonality, and trends
3. **Occupancy Modeling**: Fits logistic regression to predict occupancy probability based on price
4. **Revenue Optimization**: Simulates prices to find revenue-maximizing point
5. **Safe Ranges**: Calculates min/max prices maintaining 97%+ of optimal revenue
6. **Explanations**: Generates plain-English insights about pricing sensitivity

### API Endpoints

- `POST /v1/analyze` - Upload CSV and get pricing recommendations
- `GET /v1/template` - Download CSV template
- `POST /v1/billing/create-checkout-session` - Create Stripe checkout
- `POST /v1/billing/webhook` - Handle Stripe webhooks
- `GET /v1/billing/status` - Check subscription status

## Development

### Run Tests

**Backend:**

```bash
cd apps/api
pytest
```

**Frontend:**

```bash
cd apps/web
npm test
```

### Format Code

```bash
npm run format  # Formats web
cd apps/api && black . && ruff check --fix .  # Formats API
```

### Database Migrations

```bash
cd apps/api
alembic revision --autogenerate -m "Description"
alembic upgrade head
```

### Regenerate Sample CSV Files

Sample CSV files are automatically generated with dates from the last 90 days to ensure they're always current:

```bash
# Regenerate all sample files with current dates
docker-compose exec api python generate_samples.py
```

This updates:
- `apps/api/samples/sample_daily.csv`
- `apps/api/samples/sample_booking.csv`
- `apps/api/samples/sample_airbnb.csv`
- `apps/web/public/samples/` (all three files)

## Stripe Setup

1. Create account at https://stripe.com
2. Get test API keys from Dashboard
3. Create a Product:
   - Name: "StayPricer Pro"
   - Billing: Recurring, Monthly
   - Price: $29/month (or your choice)
4. Copy the Price ID to `.env` as `STRIPE_PRICE_ID`
5. Set up webhook endpoint:
   - URL: `http://localhost:8000/v1/billing/webhook`
   - Events: `checkout.session.completed`, `customer.subscription.deleted`
   - Copy webhook secret to `.env`

### Test Stripe Locally

Use Stripe CLI:

```bash
stripe listen --forward-to localhost:8000/v1/billing/webhook
stripe trigger checkout.session.completed
```

## Architecture

```
price-pilot/
├── apps/
│   ├── web/          # Next.js frontend
│   │   ├── app/      # App router pages
│   │   ├── components/
│   │   ├── lib/      # Utilities
│   │   └── public/   # Static assets
│   └── api/          # FastAPI backend
│       ├── alembic/  # Database migrations
│       ├── models/   # SQLAlchemy models
│       ├── services/ # Business logic
│       ├── routers/  # API routes
│       └── tests/    # Unit tests
├── infra/            # Infrastructure configs (if needed)
└── docker-compose.yml
```

## Deployment

### Docker Production

Build production images:

```bash
docker build -t pricepilot-api ./apps/api
docker build -t pricepilot-web --target production ./apps/web
```

### Environment Variables

Set these in production:

- Generate secure `API_SECRET_KEY`
- Use production Stripe keys
- Set `DATABASE_URL` to production database
- Configure `CORS_ORIGINS` to your domain

## Free Tier & Rate Limiting

- **Free Users**: 1 analysis (tracked via localStorage + IP)
- **Rate Limit**: 10 requests per IP per hour
- **Subscribed Users**: Unlimited analyses

## Troubleshooting

### Database Connection Error

- Ensure PostgreSQL is running: `docker-compose up postgres`
- Check `DATABASE_URL` in `.env`

### API Not Starting

- Check Python version: `python --version` (should be 3.11+)
- Install dependencies: `pip install -r requirements.txt`
- Run migrations: `alembic upgrade head`

### Frontend Build Errors

- Clear cache: `rm -rf .next node_modules`
- Reinstall: `npm install`

### Stripe Webhooks Not Working

- Use Stripe CLI for local testing
- Verify webhook secret matches Stripe dashboard
- Check endpoint is accessible

## License

MIT

## Support

For issues or questions, please open a GitHub issue.

---

**StayPricer** - Built with ❤️ for Airbnb hosts
