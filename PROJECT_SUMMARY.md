# StayPricer - Project Summary

## 📊 What is StayPricer?

StayPricer is a full-stack SaaS MVP that helps Airbnb hosts optimize their pricing using AI/ML analysis. Upload booking history, get data-driven price recommendations with revenue projections.

## 🏗️ Architecture

### Technology Stack

**Frontend:**

- Next.js 14 (App Router)
- TypeScript (strict mode)
- Tailwind CSS + shadcn/ui
- Recharts for visualizations

**Backend:**

- FastAPI (Python 3.11+)
- PostgreSQL + SQLAlchemy
- scikit-learn for ML
- pandas/numpy for data processing

**Infrastructure:**

- Docker + Docker Compose
- Alembic for migrations
- Stripe for payments

### Key Features Implemented

✅ **CSV Upload & Parsing**

- Supports 2 formats (daily occupancy, per-booking)
- Client & server-side validation
- Template download

✅ **Pricing Analysis Algorithm**

- Logistic regression for occupancy prediction
- Revenue optimization via price simulation
- Safe range calculation (97% of optimal)
- Plain-English explanations
- Price elasticity analysis

✅ **User Interface**

- Landing page with product copy
- Upload interface with drag-and-drop
- Results page with charts & recommendations
- Billing page with Stripe integration

✅ **Subscription System**

- Free tier: 1 analysis (localStorage + IP tracking)
- Pro tier: Unlimited analyses ($29/month)
- Stripe Checkout integration
- Webhook handling for subscription events

✅ **Security & Rate Limiting**

- IP-based rate limiting
- CORS protection
- API key between services
- Environment-based configuration

✅ **Testing**

- Unit tests for CSV parser
- Unit tests for pricing algorithm
- pytest configuration

✅ **Deployment Ready**

- Docker Compose for local dev
- Production Dockerfiles
- Environment configuration
- Health check endpoints

## 📁 Project Structure

```
price-pilot/
├── apps/
│   ├── api/                    # FastAPI Backend
│   │   ├── alembic/           # Database migrations
│   │   ├── routers/           # API endpoints
│   │   │   ├── analyze.py     # CSV upload & analysis
│   │   │   └── billing.py     # Stripe integration
│   │   ├── services/          # Business logic
│   │   │   ├── csv_parser.py  # CSV parsing & validation
│   │   │   ├── pricing_analyzer.py  # ML analysis
│   │   │   └── auth.py        # Auth & rate limiting
│   │   ├── tests/             # Unit tests
│   │   ├── models.py          # Database models
│   │   ├── main.py            # FastAPI app
│   │   └── requirements.txt   # Python dependencies
│   │
│   └── web/                   # Next.js Frontend
│       ├── app/               # Pages (App Router)
│       │   ├── page.tsx       # Landing page
│       │   ├── app/
│       │   │   ├── page.tsx   # Upload page
│       │   │   └── results/page.tsx  # Results page
│       │   └── billing/page.tsx  # Billing page
│       ├── components/ui/     # Reusable UI components
│       ├── lib/               # Utilities
│       └── public/samples/    # Sample CSV files
│
├── docker-compose.yml         # Local development setup
├── .env.example               # Environment template
├── README.md                  # Main documentation
├── QUICKSTART.md              # Quick start guide
├── DEPLOYMENT.md              # Deployment instructions
└── CONTRIBUTING.md            # Contribution guidelines
```

## 🔬 Analysis Algorithm

The pricing recommendation engine works as follows:

1. **Data Cleaning**
   - Remove outliers (prices > 5x median)
   - Filter invalid data
   - Handle missing values

2. **Feature Engineering**
   - Day of week (one-hot encoding)
   - Month/seasonality (one-hot encoding)
   - Price scaling (relative to median)

3. **Occupancy Modeling**
   - Logistic regression: P(occupied | price, features)
   - Balanced class weights
   - AUC metric for model quality

4. **Revenue Optimization**
   - Simulate prices: 0.7x to 1.4x median
   - Calculate: revenue = price × P(occupied)
   - Find argmax(revenue)

5. **Safe Range**
   - Prices achieving ≥97% of optimal revenue
   - Ensures buffer for price flexibility

6. **Explanation Generation**
   - Analyze price sensitivity
   - Identify weekday patterns
   - Describe elasticity in plain English

## 🚀 Getting Started

**Fastest way:**

```bash
git clone <repo>
cd price-pilot
cp .env.example .env
# Edit .env with Stripe keys
docker-compose up --build
# Visit http://localhost:3000
```

**See QUICKSTART.md for details**

## 📊 API Endpoints

### Analysis

- `POST /v1/analyze` - Upload CSV and get recommendations
- `GET /v1/analysis/{id}` - Retrieve past analysis
- `GET /v1/template` - Download CSV template

### Billing

- `POST /v1/billing/create-checkout-session` - Create Stripe checkout
- `POST /v1/billing/webhook` - Handle Stripe webhooks
- `GET /v1/billing/status` - Check subscription status

### Health

- `GET /` - API info
- `GET /health` - Health check

## 🎨 Design Decisions

### Why This Tech Stack?

**Next.js 14:** Modern React framework with excellent DX, built-in optimization, and App Router for better routing.

**FastAPI:** High-performance Python API framework with automatic OpenAPI docs and async support.

**PostgreSQL:** Robust relational database, perfect for structured data (users, subscriptions, analyses).

**scikit-learn:** Battle-tested ML library, logistic regression is perfect for binary occupancy prediction.

**Stripe:** Industry-standard payment processing with excellent developer experience.

### Architectural Choices

**Monorepo:** Keeps frontend and backend together, easier development.

**Docker Compose:** Simple local development, easy to deploy anywhere.

**Guest Mode:** No forced signup, low friction for free tier users.

**IP-based Rate Limiting:** Simple MVP approach, no complex auth needed for free tier.

**SQLAlchemy + Alembic:** Proper database management with versioned migrations.

## 🔐 Security Considerations

- Environment variables for secrets
- CORS protection
- IP hashing for privacy
- Rate limiting to prevent abuse
- Stripe webhook signature verification
- Input validation on client and server

## 📈 Scalability

The architecture supports scaling:

**Horizontal Scaling:**

- Stateless API (can run multiple instances)
- Database connection pooling
- Redis for caching (can be added)

**Vertical Scaling:**

- Docker resource limits configurable
- Database can be moved to managed service
- CDN for static assets

**Cost Optimization:**

- Serverless option available (Vercel + Railway)
- Can start small and scale up
- Only pay for what you use

## 🧪 Testing

**Backend:**

- CSV parser tests (formats, validation)
- Pricing analyzer tests (algorithm correctness)
- Run with: `cd apps/api && pytest`

**Frontend:**

- ESLint configuration
- Prettier for formatting
- Can add Jest/React Testing Library

## 📚 Documentation

- **README.md** - Comprehensive overview & setup
- **QUICKSTART.md** - 5-minute getting started
- **DEPLOYMENT.md** - Production deployment guide
- **CONTRIBUTING.md** - Contribution guidelines
- **Code comments** - Inline documentation

## 🎯 Next Steps for Production

1. **Configure Stripe**
   - Create subscription product
   - Set up webhooks
   - Test with Stripe test mode

2. **Deploy**
   - Choose hosting (Docker VPS, Vercel+Railway, AWS)
   - Set up domain and SSL
   - Configure environment variables

3. **Monitor**
   - Set up error tracking (Sentry)
   - Monitor API performance
   - Track user analytics

4. **Iterate**
   - Collect user feedback
   - Improve pricing algorithm
   - Add features (dynamic pricing, integrations)

## 💡 Potential Enhancements

**Features:**

- Export recommendations to PDF
- Email reports
- Multiple properties per user
- Airbnb API integration for auto-import
- Dynamic pricing calendar
- Competitor pricing analysis

**Technical:**

- Add Redis caching
- Implement proper user authentication
- Add more sophisticated ML models
- Real-time price updates
- Mobile app (React Native)

**Business:**

- Referral program
- Team accounts
- White-label option
- API access tier

## 📞 Support

- GitHub Issues for bugs
- Discussions for questions
- Email: support@pricepilot.com (configure)

## 📄 License

MIT License - See LICENSE file

---

**Built with ❤️ for Airbnb hosts**

This is a production-ready MVP that can be deployed and monetized immediately. The code is clean, documented, and follows best practices. Ready to help hosts optimize their pricing!
