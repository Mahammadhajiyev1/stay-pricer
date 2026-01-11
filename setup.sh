#!/bin/bash
set -e

echo "🚀 Starting PricePilot setup..."

# Check prerequisites
command -v docker >/dev/null 2>&1 || { echo "❌ Docker is required but not installed. Aborting." >&2; exit 1; }
command -v docker-compose >/dev/null 2>&1 || { echo "❌ Docker Compose is required but not installed. Aborting." >&2; exit 1; }

# Copy .env if not exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your Stripe keys before starting the app!"
    echo "   Get them from: https://dashboard.stripe.com/test/apikeys"
else
    echo "✅ .env file already exists"
fi

# Install root dependencies
echo "📦 Installing root dependencies..."
npm install

# Install web dependencies
echo "📦 Installing web app dependencies..."
cd apps/web
npm install
cd ../..

# Install API dependencies
echo "🐍 Setting up Python virtual environment..."
cd apps/api
python3 -m venv venv
source venv/bin/activate || . venv/Scripts/activate
pip install --upgrade pip
pip install -r requirements.txt
cd ../..

echo ""
echo "✅ Setup complete!"
echo ""
echo "📋 Next steps:"
echo "   1. Edit .env and add your Stripe credentials"
echo "   2. Run 'docker-compose up --build' to start the app"
echo "   3. Visit http://localhost:3000"
echo ""
echo "📚 See README.md for more details"

