# Deployment Guide

## Production Deployment Options

### Option 1: Docker Compose on VPS (Simplest)

**Requirements:**

- VPS with Docker (DigitalOcean, AWS EC2, etc.)
- Domain name
- 2GB+ RAM

**Steps:**

1. **Setup server**

```bash
ssh user@your-server
sudo apt update && sudo apt install docker.io docker-compose
```

2. **Clone and configure**

```bash
git clone <your-repo>
cd price-pilot
cp .env.example .env
nano .env  # Add production values
```

3. **Update environment variables**

```env
DATABASE_URL=postgresql://pricepilot:STRONG_PASSWORD@postgres:5432/pricepilot
API_SECRET_KEY=<generate-random-secret>
CORS_ORIGINS=https://yourdomain.com

# Production Stripe keys
STRIPE_SECRET_KEY=sk_live_...
STRIPE_PUBLISHABLE_KEY=pk_live_...
STRIPE_PRICE_ID=price_...
STRIPE_WEBHOOK_SECRET=whsec_...

NEXT_PUBLIC_API_URL=https://api.yourdomain.com
```

4. **Start services**

```bash
docker-compose up -d --build
```

5. **Setup Nginx reverse proxy**

```nginx
# /etc/nginx/sites-available/pricepilot
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}

server {
    listen 80;
    server_name api.yourdomain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/pricepilot /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

6. **Setup SSL with Certbot**

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com -d api.yourdomain.com
```

### Option 2: Vercel (Frontend) + Railway (Backend + DB)

**Frontend on Vercel:**

1. Push to GitHub
2. Import to Vercel
3. Set environment variables:
   ```
   NEXT_PUBLIC_API_URL=https://your-api.railway.app
   ```
4. Deploy

**Backend on Railway:**

1. Create new project on Railway
2. Add PostgreSQL database
3. Add new service from GitHub (select `apps/api`)
4. Set environment variables from your .env
5. Add Dockerfile path: `apps/api/Dockerfile`
6. Deploy

**Stripe Webhooks:**

```bash
# Point webhook to: https://your-api.railway.app/v1/billing/webhook
# Select events: checkout.session.completed, customer.subscription.*
```

### Option 3: AWS (Production Scale)

**Services:**

- ECS Fargate (containers)
- RDS PostgreSQL (database)
- ALB (load balancer)
- Route53 (DNS)
- CloudFront (CDN)

**Architecture:**

```
CloudFront → ALB → ECS (Web)
                 → ECS (API) → RDS
```

See AWS deployment guide for detailed instructions.

## Environment Variables Reference

### Required for Production

```env
# Database
DATABASE_URL=postgresql://user:password@host:5432/dbname

# API Security
API_SECRET_KEY=<generate-with-openssl-rand-hex-32>
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# Stripe (Production)
STRIPE_SECRET_KEY=sk_live_...
STRIPE_PUBLISHABLE_KEY=pk_live_...
STRIPE_PRICE_ID=price_...
STRIPE_WEBHOOK_SECRET=whsec_...

# Frontend
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
```

### Optional

```env
# Email (for magic link auth)
RESEND_API_KEY=re_...
EMAIL_FROM=noreply@yourdomain.com

# Rate Limiting
FREE_ANALYSES_LIMIT=1
RATE_LIMIT_PER_IP=10
```

## Security Checklist

- [ ] Change all default passwords
- [ ] Generate strong `API_SECRET_KEY`
- [ ] Use production Stripe keys
- [ ] Enable HTTPS (SSL certificates)
- [ ] Set proper CORS origins
- [ ] Enable database backups
- [ ] Set up monitoring (logs, errors)
- [ ] Configure rate limiting
- [ ] Review and limit exposed ports
- [ ] Set up firewall rules

## Monitoring

### Health Checks

- Frontend: `https://yourdomain.com`
- API: `https://api.yourdomain.com/health`
- Database: Check RDS/PostgreSQL logs

### Logs

**Docker:**

```bash
docker-compose logs -f web
docker-compose logs -f api
docker-compose logs -f postgres
```

**Production:**

- Set up centralized logging (CloudWatch, Datadog, etc.)
- Monitor error rates
- Track API response times
- Monitor database performance

## Backups

### Database

**Automated backup (cron):**

```bash
#!/bin/bash
# backup-db.sh
DATE=$(date +%Y%m%d_%H%M%S)
docker exec pricepilot-postgres pg_dump -U pricepilot pricepilot > backup_$DATE.sql
```

**Restore:**

```bash
docker exec -i pricepilot-postgres psql -U pricepilot pricepilot < backup.sql
```

## Scaling

### Horizontal Scaling

1. **Multiple API instances** behind load balancer
2. **Separate database** (managed PostgreSQL)
3. **CDN** for static assets
4. **Redis** for caching (optional)

### Performance Optimization

- Enable connection pooling
- Add database indexes
- Implement caching layer
- Optimize Docker images
- Use CDN for frontend assets

## Troubleshooting

### Common Issues

**Database connection errors:**

```bash
# Check database is running
docker-compose ps postgres
# Check connection string
echo $DATABASE_URL
```

**Stripe webhook failures:**

- Verify webhook URL is accessible
- Check webhook secret matches
- Review Stripe dashboard logs

**CORS errors:**

- Verify `CORS_ORIGINS` includes your domain
- Check API is accessible from frontend

## Updates & Maintenance

### Update application:

```bash
git pull
docker-compose down
docker-compose up -d --build
```

### Database migrations:

```bash
docker-compose exec api alembic upgrade head
```

### View logs:

```bash
docker-compose logs -f
```

## Cost Estimation

**Small scale (< 1000 users):**

- VPS: $10-20/month
- Domain: $10-15/year
- Total: ~$15-25/month

**Medium scale (1000-10,000 users):**

- VPS/Cloud: $50-100/month
- Managed DB: $15-30/month
- CDN: $10-20/month
- Total: ~$75-150/month

## Support

For deployment issues:

1. Check logs first
2. Review this guide
3. Check GitHub issues
4. Open new issue with logs
