#!/bin/bash
# Project Structure Verification Script

echo "🔍 Verifying PricePilot Project Structure..."
echo ""

ERRORS=0
WARNINGS=0

# Function to check file exists
check_file() {
    if [ -f "$1" ]; then
        echo "✓ $1"
    else
        echo "✗ MISSING: $1"
        ((ERRORS++))
    fi
}

# Function to check directory exists
check_dir() {
    if [ -d "$1" ]; then
        echo "✓ $1/"
    else
        echo "✗ MISSING: $1/"
        ((ERRORS++))
    fi
}

echo "📁 Root Files:"
check_file "package.json"
check_file "docker-compose.yml"
check_file "README.md"
check_file "QUICKSTART.md"
check_file "DEPLOYMENT.md"
check_file "CONTRIBUTING.md"
check_file "PROJECT_SUMMARY.md"
check_file "HANDOFF.md"
check_file "LICENSE"
check_file "setup.sh"
check_file "health-check.sh"

echo ""
echo "🐍 Backend (API):"
check_dir "apps/api"
check_file "apps/api/main.py"
check_file "apps/api/config.py"
check_file "apps/api/database.py"
check_file "apps/api/models.py"
check_file "apps/api/requirements.txt"
check_file "apps/api/Dockerfile"
check_file "apps/api/alembic.ini"

echo ""
echo "📡 API Routers:"
check_file "apps/api/routers/__init__.py"
check_file "apps/api/routers/analyze.py"
check_file "apps/api/routers/billing.py"

echo ""
echo "⚙️ API Services:"
check_file "apps/api/services/__init__.py"
check_file "apps/api/services/csv_parser.py"
check_file "apps/api/services/pricing_analyzer.py"
check_file "apps/api/services/auth.py"

echo ""
echo "🧪 API Tests:"
check_file "apps/api/tests/__init__.py"
check_file "apps/api/tests/test_csv_parser.py"
check_file "apps/api/tests/test_pricing_analyzer.py"

echo ""
echo "📊 Sample Data:"
check_file "apps/api/samples/sample_daily.csv"
check_file "apps/api/samples/sample_booking.csv"

echo ""
echo "💻 Frontend (Web):"
check_dir "apps/web"
check_file "apps/web/package.json"
check_file "apps/web/tsconfig.json"
check_file "apps/web/next.config.js"
check_file "apps/web/tailwind.config.js"
check_file "apps/web/Dockerfile"

echo ""
echo "🎨 Web Pages:"
check_file "apps/web/app/page.tsx"
check_file "apps/web/app/layout.tsx"
check_file "apps/web/app/globals.css"
check_file "apps/web/app/app/page.tsx"
check_file "apps/web/app/app/layout.tsx"
check_file "apps/web/app/app/results/page.tsx"
check_file "apps/web/app/billing/page.tsx"

echo ""
echo "🧩 UI Components:"
check_file "apps/web/components/ui/button.tsx"
check_file "apps/web/components/ui/card.tsx"
check_file "apps/web/components/ui/input.tsx"
check_file "apps/web/components/ui/toast.tsx"
check_file "apps/web/components/ui/toaster.tsx"
check_file "apps/web/components/ui/use-toast.ts"

echo ""
echo "🔧 Web Utilities:"
check_file "apps/web/lib/utils.ts"

echo ""
echo "📦 Web Samples:"
check_file "apps/web/public/samples/sample_daily.csv"
check_file "apps/web/public/samples/sample_booking.csv"

echo ""
echo "═══════════════════════════════════════════"
if [ $ERRORS -eq 0 ]; then
    echo "✅ All files present! Project structure is complete."
    echo ""
    echo "🚀 Next steps:"
    echo "   1. Run: cp .env.example .env"
    echo "   2. Edit .env with your Stripe keys (optional)"
    echo "   3. Run: docker-compose up --build"
    echo "   4. Visit: http://localhost:3000"
    exit 0
else
    echo "❌ Found $ERRORS missing files/directories"
    echo "   Please review the structure and ensure all files are created."
    exit 1
fi

