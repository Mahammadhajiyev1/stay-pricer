import pytest
import pandas as pd
import numpy as np
from services.pricing_analyzer import PricingAnalyzer
from datetime import datetime, timedelta


def create_sample_data(days=60, base_price=150):
    """Create sample booking data for testing."""
    dates = pd.date_range(start='2024-01-01', periods=days)
    
    data = []
    for i, date in enumerate(dates):
        # Simulate price variation
        price = base_price + np.random.randint(-20, 20)
        
        # Simulate occupancy based on price and day of week
        day_of_week = date.dayofweek
        is_weekend = day_of_week >= 5
        
        # Higher prices = lower occupancy, weekends = higher occupancy
        base_prob = 0.7 if is_weekend else 0.5
        price_effect = -0.1 * (price - base_price) / base_price
        occupancy_prob = base_prob + price_effect
        
        occupied = 1 if np.random.random() < occupancy_prob else 0
        
        data.append({
            'date': date,
            'price': price,
            'occupied': occupied,
            'weekday': date.day_name()
        })
    
    return pd.DataFrame(data)


def test_analyzer_initialization():
    """Test analyzer initialization."""
    df = create_sample_data()
    analyzer = PricingAnalyzer(df)
    
    assert analyzer.df is not None
    assert len(analyzer.df) > 0


def test_data_cleaning():
    """Test data cleaning removes outliers."""
    df = create_sample_data()
    # Add some outliers
    df.loc[0, 'price'] = 10000  # Extreme outlier
    df.loc[1, 'price'] = 0  # Invalid price
    
    analyzer = PricingAnalyzer(df)
    analyzer._clean_data()
    
    # Check outliers are removed
    assert analyzer.df['price'].max() < 1000
    assert analyzer.df['price'].min() > 0


def test_feature_engineering():
    """Test feature engineering creates expected features."""
    df = create_sample_data()
    analyzer = PricingAnalyzer(df)
    analyzer._clean_data()
    analyzer._engineer_features()
    
    # Check day of week features
    day_features = [col for col in analyzer.df.columns if col.startswith('day_')]
    assert len(day_features) > 0
    
    # Check month features
    month_features = [col for col in analyzer.df.columns if col.startswith('month_')]
    assert len(month_features) > 0
    
    # Check price scaling
    assert 'price_scaled' in analyzer.df.columns


def test_model_training():
    """Test model training completes successfully."""
    df = create_sample_data()
    analyzer = PricingAnalyzer(df)
    analyzer._clean_data()
    analyzer._engineer_features()
    analyzer._train_model()
    
    assert analyzer.model is not None
    assert analyzer.scaler is not None
    assert hasattr(analyzer, 'auc')


def test_full_analysis():
    """Test complete analysis pipeline."""
    df = create_sample_data()
    analyzer = PricingAnalyzer(df)
    
    results = analyzer.analyze()
    
    # Check required fields
    assert 'recommended_price' in results
    assert 'safe_min' in results
    assert 'safe_max' in results
    assert 'expected_uplift_percent' in results
    assert 'explanation' in results
    assert 'charts' in results
    assert 'model_diagnostics' in results
    
    # Check reasonable values
    assert results['recommended_price'] > 0
    assert results['safe_min'] <= results['recommended_price']
    assert results['safe_max'] >= results['recommended_price']
    
    # Check charts have data
    assert len(results['charts']['revenue_curve']) > 0
    assert len(results['charts']['occupancy_curve']) > 0


def test_price_optimization():
    """Test price optimization finds reasonable recommendation."""
    df = create_sample_data(base_price=150)
    analyzer = PricingAnalyzer(df)
    analyzer._clean_data()
    analyzer._engineer_features()
    analyzer._train_model()
    
    recommendations = analyzer._optimize_price()
    
    # Recommended price should be reasonably close to current median
    current_median = recommendations['current_median_price']
    recommended = recommendations['recommended_price']
    
    assert 0.7 * current_median <= recommended <= 1.4 * current_median
    
    # Safe range should contain recommended price
    assert recommendations['safe_min'] <= recommended <= recommendations['safe_max']


def test_occupancy_prediction():
    """Test occupancy prediction returns valid probabilities."""
    df = create_sample_data()
    analyzer = PricingAnalyzer(df)
    analyzer._clean_data()
    analyzer._engineer_features()
    analyzer._train_model()
    
    # Test various prices
    test_prices = [100, 150, 200, 250]
    for price in test_prices:
        occupancy = analyzer._predict_avg_occupancy(price)
        assert 0 <= occupancy <= 1


def test_explanation_generation():
    """Test explanation is generated with meaningful content."""
    df = create_sample_data()
    analyzer = PricingAnalyzer(df)
    analyzer._clean_data()
    analyzer._engineer_features()
    analyzer._train_model()
    
    explanation = analyzer._generate_explanation()
    
    assert len(explanation) > 50
    assert 'occupancy' in explanation.lower()
    assert 'price' in explanation.lower()

