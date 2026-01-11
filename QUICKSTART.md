# StayPricer - Quick Start Guide

## 🚀 Get Running in 5 Minutes

### Prerequisites

- Docker & Docker Compose installed
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)

### Option 1: Docker (Recommended)

1. **Clone and setup**

```bash
git clone <your-repo>
cd price-pilot
cp .env.example .env
```

2. **Configure Stripe (Important!)**

   Edit `.env` and add your Stripe test keys:

   ```bash
   # Get from https://dashboard.stripe.com/test/apikeys
   STRIPE_SECRET_KEY=sk_test_...
   STRIPE_PUBLISHABLE_KEY=pk_test_...
   STRIPE_PRICE_ID=price_...  # Create a subscription product first
   ```

3. **Start everything**

```bash
docker-compose up --build
```

4. **Access the app**
   - Frontend: http://localhost:3000
   - API docs: http://localhost:8000/docs

### Option 2: Local Development

1. **Setup**

```bash
chmod +x setup.sh
./setup.sh
```

2. **Edit .env with your Stripe keys**

3. **Start PostgreSQL**

```bash
docker-compose up postgres
```

4. **Start API** (new terminal)

```bash
cd apps/api
source venv/bin/activate
alembic upgrade head
uvicorn main:app --reload
```

5. **Start Web** (new terminal)

```bash
cd apps/web
npm install
npm run dev
```

6. **Visit** http://localhost:3000

## 📊 Test with Sample Data

1. Go to http://localhost:3000
2. Click "Upload CSV"
3. Download the template or use sample files in:
   - `apps/api/samples/sample_daily.csv`
   - `apps/api/samples/sample_booking.csv`
4. Upload and see your results!

## 🔧 Common Issues

**Port already in use:**

```bash
docker-compose down
# Change ports in docker-compose.yml
```

**Database connection error:**

```bash
docker-compose down -v  # Clear volumes
docker-compose up postgres  # Restart DB
```

**Stripe not configured:**

- The app works without Stripe for the free tier
- You'll just see an error message on the billing page

## 📚 Next Steps

- Read the full [README.md](README.md)
- Configure Stripe webhooks for production
- Customize the pricing algorithm in `apps/api/services/pricing_analyzer.py`
- Deploy to your favorite platform (see README for deployment guide)

## 🆘 Getting Help

- Check logs: `docker-compose logs -f`
- API health: http://localhost:8000/health
- Open an issue on GitHub
