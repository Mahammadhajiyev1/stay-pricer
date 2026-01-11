#!/usr/bin/env python3
"""
Generate sample CSV files with current dates for testing.
Run this script to update all sample CSV files with recent dates.
"""

import pandas as pd
from datetime import datetime, timedelta
import random
import os

# Get current date
today = datetime.now()
# Start from 90 days ago to have good historical data
start_date = today - timedelta(days=90)


def generate_daily_csv(output_path: str):
    """Generate sample_daily.csv with recent dates."""
    dates = []
    prices = []
    occupied = []
    
    # Generate 60 days of data
    for i in range(60):
        date = start_date + timedelta(days=i)
        dates.append(date.strftime('%Y-%m-%d'))
        
        # Weekend pricing (Friday, Saturday)
        is_weekend = date.weekday() >= 4
        base_price = 180 if is_weekend else 150
        
        # Add some randomness
        price = base_price + random.randint(-20, 30)
        prices.append(price)
        
        # Higher occupancy on weekends
        occupancy_chance = 0.75 if is_weekend else 0.60
        occupied.append(1 if random.random() < occupancy_chance else 0)
    
    df = pd.DataFrame({
        'date': dates,
        'price': prices,
        'occupied': occupied
    })
    
    df.to_csv(output_path, index=False)
    print(f"✅ Generated {output_path}")


def generate_booking_csv(output_path: str):
    """Generate sample_booking.csv with recent dates."""
    bookings = []
    
    current = start_date
    while current < today - timedelta(days=3):
        # Random stay length (1-5 nights)
        nights = random.randint(1, 5)
        check_out = current + timedelta(days=nights)
        
        # Simulate some gaps between bookings
        if random.random() < 0.7:  # 70% chance of booking
            # Weekend pricing
            avg_price = 175 if current.weekday() >= 4 else 145
            nightly_price = avg_price + random.randint(-15, 25)
            
            bookings.append({
                'check_in': current.strftime('%Y-%m-%d'),
                'check_out': check_out.strftime('%Y-%m-%d'),
                'nightly_price': nightly_price
            })
        
        # Move to next potential booking (random gap of 1-4 days)
        current = check_out + timedelta(days=random.randint(1, 4))
    
    df = pd.DataFrame(bookings)
    df.to_csv(output_path, index=False)
    print(f"✅ Generated {output_path}")


def generate_airbnb_csv(output_path: str):
    """Generate sample_airbnb.csv with recent dates."""
    bookings = []
    confirmation_codes = [
        'HM4KQXB9FY', 'HM5LRYA0GZ', 'HM6MSZB1HA', 'HM7NTAC2IB',
        'HM8OUBD3JC', 'HM9PVCE4KD', 'HN0QWDF5LE', 'HN1RXEG6MF',
        'HN2SYFH7NG', 'HN3TZGI8OH', 'HN4UAHJ9PI', 'HN5VBIK0QJ',
        'HN6WCJL1RK', 'HN7XDKM2SL', 'HN8YELN3TM', 'HN9ZFMO4UN'
    ]
    
    guests = [
        'John Smith', 'Jane Doe', 'Mike Johnson', 'Sarah Williams',
        'David Brown', 'Emily Davis', 'Robert Miller', 'Lisa Wilson',
        'James Moore', 'Patricia Taylor', 'Christopher Anderson',
        'Jennifer Thomas', 'Michael Jackson', 'Linda White',
        'Daniel Harris', 'Barbara Martin'
    ]
    
    current = start_date
    booking_idx = 0
    
    while current < today - timedelta(days=2) and booking_idx < len(confirmation_codes):
        # Random stay length (1-5 nights)
        nights = random.randint(1, 5)
        end_date = current + timedelta(days=nights)
        
        # Simulate some gaps
        if random.random() < 0.7:  # 70% chance of booking
            # Weekend pricing
            avg_price = 175 if current.weekday() >= 4 else 145
            nightly_price = avg_price + random.randint(-15, 25)
            total_earnings = nightly_price * nights
            
            bookings.append({
                'Confirmation Code': confirmation_codes[booking_idx],
                'Start Date': current.strftime('%Y-%m-%d'),
                'End Date': end_date.strftime('%Y-%m-%d'),
                'Nights': nights,
                'Guest': guests[booking_idx % len(guests)],
                'Listing': 'Cozy Downtown Apartment',
                'Earnings': f"{total_earnings:.2f}",
                'Status': 'Confirmed'
            })
            booking_idx += 1
        
        # Move to next potential booking
        current = end_date + timedelta(days=random.randint(1, 3))
    
    df = pd.DataFrame(bookings)
    df.to_csv(output_path, index=False)
    print(f"✅ Generated {output_path}")


def main():
    """Generate all sample CSV files."""
    print(f"Generating sample CSV files with dates starting from {start_date.strftime('%Y-%m-%d')}...\n")
    
    # Get the script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    samples_dir = os.path.join(script_dir, 'samples')
    
    # Ensure samples directory exists
    os.makedirs(samples_dir, exist_ok=True)
    
    # Generate all sample files
    generate_daily_csv(os.path.join(samples_dir, 'sample_daily.csv'))
    generate_booking_csv(os.path.join(samples_dir, 'sample_booking.csv'))
    generate_airbnb_csv(os.path.join(samples_dir, 'sample_airbnb.csv'))
    
    # Also generate for web public directory
    web_samples_dir = os.path.join(script_dir, '..', 'web', 'public', 'samples')
    os.makedirs(web_samples_dir, exist_ok=True)
    
    generate_daily_csv(os.path.join(web_samples_dir, 'sample_daily.csv'))
    generate_booking_csv(os.path.join(web_samples_dir, 'sample_booking.csv'))
    generate_airbnb_csv(os.path.join(web_samples_dir, 'sample_airbnb.csv'))
    
    print(f"\n✨ All sample files generated successfully!")
    print(f"📅 Date range: {start_date.strftime('%Y-%m-%d')} to {today.strftime('%Y-%m-%d')}")


if __name__ == '__main__':
    main()

