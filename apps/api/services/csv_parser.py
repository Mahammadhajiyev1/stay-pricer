import pandas as pd
import numpy as np
from typing import Tuple, Optional, Dict, Any
from datetime import datetime
import io


class CSVParser:
    """Parse and validate CSV files in different formats."""
    
    @staticmethod
    def detect_format(df: pd.DataFrame) -> str:
        """Detect CSV format: 'daily', 'booking', or 'airbnb'."""
        columns = set(df.columns.str.lower())
        
        # Format A: daily occupancy
        if 'date' in columns and 'price' in columns and 'occupied' in columns:
            return 'daily'
        
        # Format B: per-booking
        if 'check_in' in columns and 'check_out' in columns and 'nightly_price' in columns:
            return 'booking'
        
        # Format C: Airbnb export (various possible column names)
        # Check for Airbnb-specific columns
        airbnb_indicators = [
            'start date', 'end date', 'confirmation code',
            'nights', 'guest', 'listing', 'earnings',
            'payout', 'status'
        ]
        
        # If we find several Airbnb-specific columns, it's likely an Airbnb export
        matches = sum(1 for indicator in airbnb_indicators if indicator in columns)
        if matches >= 3:
            return 'airbnb'
        
        raise ValueError(
            "CSV format not recognized. Expected either:\n"
            "Format A: date, price, occupied\n"
            "Format B: check_in, check_out, nightly_price\n"
            "Format C: Airbnb reservation export (automatic detection)"
        )
    
    @staticmethod
    def parse_csv(file_content: bytes) -> pd.DataFrame:
        """Parse CSV file and return standardized DataFrame."""
        try:
            # Try to read CSV
            df = pd.read_csv(io.BytesIO(file_content))
        except Exception as e:
            raise ValueError(f"Failed to parse CSV: {str(e)}")
        
        if df.empty:
            raise ValueError("CSV file is empty")
        
        # Standardize column names
        df.columns = df.columns.str.strip().str.lower()
        
        # Detect format
        format_type = CSVParser.detect_format(df)
        
        if format_type == 'daily':
            return CSVParser._parse_daily_format(df)
        elif format_type == 'booking':
            return CSVParser._parse_booking_format(df)
        else:  # airbnb
            return CSVParser._parse_airbnb_format(df)
    
    @staticmethod
    def _parse_daily_format(df: pd.DataFrame) -> pd.DataFrame:
        """Parse daily occupancy format."""
        # Required columns
        required = ['date', 'price', 'occupied']
        missing = [col for col in required if col not in df.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
        
        # Parse date
        try:
            df['date'] = pd.to_datetime(df['date'])
        except Exception as e:
            raise ValueError(f"Failed to parse date column: {str(e)}")
        
        # Validate price
        df['price'] = pd.to_numeric(df['price'], errors='coerce')
        
        # Validate occupied (should be 0 or 1)
        df['occupied'] = pd.to_numeric(df['occupied'], errors='coerce')
        df['occupied'] = df['occupied'].fillna(0).astype(int)
        
        # Remove invalid rows
        df = df.dropna(subset=['date', 'price'])
        df = df[df['price'] > 0]
        
        # Sort by date
        df = df.sort_values('date').reset_index(drop=True)
        
        # Add weekday if not present
        if 'weekday' not in df.columns:
            df['weekday'] = df['date'].dt.day_name()
        
        return df
    
    @staticmethod
    def _parse_booking_format(df: pd.DataFrame) -> pd.DataFrame:
        """Parse per-booking format and expand to daily."""
        # Required columns
        required = ['check_in', 'check_out', 'nightly_price']
        missing = [col for col in required if col not in df.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
        
        # Parse dates
        try:
            df['check_in'] = pd.to_datetime(df['check_in'])
            df['check_out'] = pd.to_datetime(df['check_out'])
        except Exception as e:
            raise ValueError(f"Failed to parse date columns: {str(e)}")
        
        # Validate price
        df['nightly_price'] = pd.to_numeric(df['nightly_price'], errors='coerce')
        
        # Remove invalid rows
        df = df.dropna(subset=['check_in', 'check_out', 'nightly_price'])
        df = df[df['nightly_price'] > 0]
        df = df[df['check_out'] > df['check_in']]
        
        # Expand bookings to daily rows
        daily_rows = []
        for _, booking in df.iterrows():
            date_range = pd.date_range(
                start=booking['check_in'],
                end=booking['check_out'] - pd.Timedelta(days=1),
                freq='D'
            )
            for date in date_range:
                daily_rows.append({
                    'date': date,
                    'price': booking['nightly_price'],
                    'occupied': 1,
                    'weekday': date.day_name()
                })
        
        if not daily_rows:
            raise ValueError("No valid booking data found")
        
        daily_df = pd.DataFrame(daily_rows)
        
        # Get all dates in range to include unoccupied days
        min_date = daily_df['date'].min()
        max_date = daily_df['date'].max()
        all_dates = pd.date_range(start=min_date, end=max_date, freq='D')
        
        # Create full date range
        full_df = pd.DataFrame({'date': all_dates})
        full_df['weekday'] = full_df['date'].dt.day_name()
        
        # Merge with occupied days
        result = full_df.merge(
            daily_df[['date', 'price', 'occupied']],
            on='date',
            how='left'
        )
        
        # Fill unoccupied days
        result['occupied'] = result['occupied'].fillna(0).astype(int)
        # For price on unoccupied days, use median of occupied days
        median_price = daily_df['price'].median()
        result['price'] = result['price'].fillna(median_price)
        
        return result.sort_values('date').reset_index(drop=True)
    
    @staticmethod
    def _parse_airbnb_format(df: pd.DataFrame) -> pd.DataFrame:
        """Parse Airbnb reservation export format."""
        # Common Airbnb column variations
        date_start_cols = ['start date', 'check-in', 'checkin', 'arrival', 'start']
        date_end_cols = ['end date', 'check-out', 'checkout', 'departure', 'end']
        price_cols = ['nightly rate', 'rate', 'price', 'payout', 'earnings', 'total payout', 'host payout']
        status_cols = ['status', 'reservation status']
        
        # Find the actual column names
        start_col = None
        end_col = None
        price_col = None
        status_col = None
        
        for col in df.columns:
            col_lower = col.lower().strip()
            if col_lower in date_start_cols and start_col is None:
                start_col = col
            if col_lower in date_end_cols and end_col is None:
                end_col = col
            if col_lower in price_cols and price_col is None:
                price_col = col
            if col_lower in status_cols and status_col is None:
                status_col = col
        
        # Validate required columns
        if not start_col or not end_col:
            raise ValueError(
                f"Airbnb CSV must have check-in/check-out dates. Found columns: {list(df.columns)}"
            )
        
        # Create a clean dataframe with standard column names
        clean_df = pd.DataFrame()
        
        try:
            clean_df['check_in'] = pd.to_datetime(df[start_col], errors='coerce')
            clean_df['check_out'] = pd.to_datetime(df[end_col], errors='coerce')
        except Exception as e:
            raise ValueError(f"Failed to parse dates: {str(e)}")
        
        # Extract price (handle various formats and currency symbols)
        if price_col:
            try:
                # Remove currency symbols and commas, convert to float
                clean_df['nightly_price'] = df[price_col].astype(str).str.replace(
                    r'[$€£¥,\s]', '', regex=True
                ).astype(float)
            except:
                # If price extraction fails, try to estimate from payout
                clean_df['nightly_price'] = 100.0  # Default fallback
        else:
            # No price column found, use a default
            clean_df['nightly_price'] = 100.0
        
        # Filter by status if available (only confirmed bookings)
        if status_col:
            status_values = df[status_col].astype(str).str.lower()
            # Keep confirmed, accepted, and completed bookings
            valid_status = status_values.str.contains(
                'confirm|accept|complete|check', 
                case=False, 
                na=False
            )
            clean_df = clean_df[valid_status]
        
        # Remove rows with invalid dates
        clean_df = clean_df.dropna(subset=['check_in', 'check_out'])
        clean_df = clean_df[clean_df['check_out'] > clean_df['check_in']]
        clean_df = clean_df[clean_df['nightly_price'] > 0]
        
        if len(clean_df) == 0:
            raise ValueError("No valid bookings found in Airbnb CSV after filtering")
        
        # Now expand bookings to daily format (reuse existing logic)
        daily_rows = []
        for _, booking in clean_df.iterrows():
            # Calculate nightly price if we have total payout and nights
            date_range = pd.date_range(
                start=booking['check_in'],
                end=booking['check_out'] - pd.Timedelta(days=1),
                freq='D'
            )
            nights = len(date_range)
            nightly_price = booking['nightly_price']
            
            # If price seems like a total (very high), divide by nights
            if nightly_price > 1000 and nights > 0:
                nightly_price = nightly_price / nights
            
            for date in date_range:
                daily_rows.append({
                    'date': date,
                    'price': nightly_price,
                    'occupied': 1,
                    'weekday': date.day_name()
                })
        
        if not daily_rows:
            raise ValueError("No valid booking data found")
        
        daily_df = pd.DataFrame(daily_rows)
        
        # Get all dates in range to include unoccupied days
        min_date = daily_df['date'].min()
        max_date = daily_df['date'].max()
        all_dates = pd.date_range(start=min_date, end=max_date, freq='D')
        
        # Create full date range
        full_df = pd.DataFrame({'date': all_dates})
        full_df['weekday'] = full_df['date'].dt.day_name()
        
        # Merge with occupied days
        result = full_df.merge(
            daily_df[['date', 'price', 'occupied']],
            on='date',
            how='left'
        )
        
        # Fill unoccupied days
        result['occupied'] = result['occupied'].fillna(0).astype(int)
        # For price on unoccupied days, use median of occupied days
        median_price = daily_df['price'].median()
        result['price'] = result['price'].fillna(median_price)
        
        return result.sort_values('date').reset_index(drop=True)
    
    @staticmethod
    def validate_data(df: pd.DataFrame) -> Tuple[bool, Optional[str]]:
        """Validate parsed data quality."""
        if len(df) < 30:
            return False, "Insufficient data: need at least 30 days of history"
        
        # Check date range
        date_range = (df['date'].max() - df['date'].min()).days
        if date_range < 30:
            return False, "Date range too short: need at least 30 days"
        
        # Check for reasonable prices
        if df['price'].max() > 10000:
            return False, "Price values seem unrealistic (max > $10,000)"
        
        # Check occupancy rate
        occupancy_rate = df['occupied'].mean()
        if occupancy_rate < 0.05:
            return False, "Very low occupancy rate (<5%). Please check data."
        
        return True, None

