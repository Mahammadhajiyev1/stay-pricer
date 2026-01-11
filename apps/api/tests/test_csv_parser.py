import pytest
import pandas as pd
from services.csv_parser import CSVParser
import io


def test_detect_daily_format():
    """Test detection of daily format."""
    df = pd.DataFrame({
        'date': ['2024-01-01', '2024-01-02'],
        'price': [150, 150],
        'occupied': [1, 0]
    })
    assert CSVParser.detect_format(df) == 'daily'


def test_detect_booking_format():
    """Test detection of booking format."""
    df = pd.DataFrame({
        'check_in': ['2024-01-01'],
        'check_out': ['2024-01-03'],
        'nightly_price': [150]
    })
    assert CSVParser.detect_format(df) == 'booking'


def test_parse_daily_format():
    """Test parsing daily format CSV."""
    csv_content = b"""date,price,occupied
2024-01-01,150,1
2024-01-02,150,0
2024-01-03,175,1
2024-01-04,175,1
"""
    df = CSVParser.parse_csv(csv_content)
    
    assert len(df) == 4
    assert 'date' in df.columns
    assert 'price' in df.columns
    assert 'occupied' in df.columns
    assert df['price'].iloc[0] == 150
    assert df['occupied'].iloc[0] == 1


def test_parse_booking_format():
    """Test parsing booking format CSV."""
    csv_content = b"""check_in,check_out,nightly_price
2024-01-01,2024-01-03,150
2024-01-05,2024-01-07,175
"""
    df = CSVParser.parse_csv(csv_content)
    
    assert len(df) > 4  # Should expand to daily rows
    assert 'date' in df.columns
    assert 'price' in df.columns
    assert 'occupied' in df.columns


def test_validation_insufficient_data():
    """Test validation rejects insufficient data."""
    df = pd.DataFrame({
        'date': pd.date_range('2024-01-01', periods=10),
        'price': [150] * 10,
        'occupied': [1] * 10
    })
    
    valid, message = CSVParser.validate_data(df)
    assert not valid
    assert 'Insufficient' in message


def test_validation_low_occupancy():
    """Test validation warns about low occupancy."""
    df = pd.DataFrame({
        'date': pd.date_range('2024-01-01', periods=50),
        'price': [150] * 50,
        'occupied': [0] * 48 + [1, 1]  # 4% occupancy
    })
    
    valid, message = CSVParser.validate_data(df)
    assert not valid
    assert 'occupancy' in message.lower()


def test_validation_unrealistic_prices():
    """Test validation rejects unrealistic prices."""
    df = pd.DataFrame({
        'date': pd.date_range('2024-01-01', periods=50),
        'price': [15000] * 50,
        'occupied': [1] * 50
    })
    
    valid, message = CSVParser.validate_data(df)
    assert not valid
    assert 'unrealistic' in message.lower()

