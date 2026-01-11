# ✅ Airbnb CSV Support Added!

## What Was Added:

### 1. **Automatic Airbnb CSV Detection**
The app now automatically detects and parses Airbnb reservation exports with columns like:
- Confirmation Code
- Start Date / End Date
- Nights
- Guest
- Listing
- Earnings / Payout
- Status

### 2. **Smart Parsing**
- Automatically extracts check-in/check-out dates
- Handles various price column names (Earnings, Payout, Rate, etc.)
- Removes currency symbols ($, €, £, ¥)
- Filters for confirmed/completed bookings only
- Calculates nightly rates from total payouts when needed
- Expands bookings to daily format for analysis

### 3. **Sample Files**
Created sample Airbnb CSV files:
- `apps/api/samples/sample_airbnb.csv`
- `apps/web/public/samples/sample_airbnb.csv`

### 4. **Updated UI**
The upload page now highlights Airbnb exports as the recommended format with a special callout.

## How to Use:

### For Real Airbnb Hosts:
1. Go to Airbnb Host Dashboard
2. Navigate to Reservations or Transaction History
3. Export/Download CSV
4. Upload directly to StayPricer - it will automatically detect the format!

### Testing:
```bash
# Test with the sample Airbnb CSV
curl -X POST http://localhost:3000/api/v1/analyze \
  -F "file=@apps/api/samples/sample_airbnb.csv"
```

Or just upload `sample_airbnb.csv` through the web interface at http://localhost:3000/app

## What Still Works:

All original formats still work:
- ✅ Daily occupancy format (date, price, occupied)
- ✅ Per-booking format (check_in, check_out, nightly_price)
- ✅ **NEW:** Airbnb export format (automatic detection)

## Technical Details:

**File:** `apps/api/services/csv_parser.py`
- Added `_parse_airbnb_format()` method
- Enhanced `detect_format()` to recognize Airbnb columns
- Handles multiple column name variations
- Robust error handling for various Airbnb export formats

**Key Features:**
- Detects Airbnb format by looking for 3+ characteristic columns
- Handles various date formats
- Extracts nightly rate from total earnings
- Filters cancelled/pending bookings
- Fills unoccupied days with median price

## Result:

**Now hosts can upload their Airbnb data directly without any manual transformation!** 🎉

This makes StayPricer much more practical for real users.

