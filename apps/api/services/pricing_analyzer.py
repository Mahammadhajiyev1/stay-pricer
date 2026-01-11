import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score
from typing import Dict, Any, List, Tuple
import warnings
warnings.filterwarnings('ignore')


class PricingAnalyzer:
    """Analyze booking data and recommend optimal pricing."""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.model = None
        self.scaler = StandardScaler()
        self.feature_columns = []
        
    def analyze(self) -> Dict[str, Any]:
        """Run complete pricing analysis."""
        # Step 1: Clean data
        self._clean_data()
        
        # Step 2: Feature engineering
        self._engineer_features()
        
        # Step 3: Train occupancy model
        self._train_model()
        
        # Step 4: Find optimal price
        recommendations = self._optimize_price()
        
        # Step 5: Generate explanation
        explanation = self._generate_explanation()
        
        # Step 6: Prepare chart data
        charts = self._prepare_chart_data()
        
        return {
            'recommended_price': recommendations['recommended_price'],
            'safe_min': recommendations['safe_min'],
            'safe_max': recommendations['safe_max'],
            'expected_uplift_percent': recommendations['expected_uplift_percent'],
            'current_median_price': recommendations['current_median_price'],
            'explanation': explanation,
            'charts': charts,
            'model_diagnostics': {
                'auc': recommendations.get('auc', 0),
                'sample_size': len(self.df),
                'occupancy_rate': self.df['occupied'].mean(),
                'date_range': {
                    'start': self.df['date'].min().strftime('%Y-%m-%d'),
                    'end': self.df['date'].max().strftime('%Y-%m-%d')
                }
            }
        }
    
    def _clean_data(self):
        """Clean and prepare data."""
        # Remove rows with missing critical data
        self.df = self.df.dropna(subset=['date', 'price', 'occupied'])
        
        # Remove extreme outliers (price > 5x median)
        median_price = self.df['price'].median()
        self.df = self.df[self.df['price'] <= 5 * median_price]
        self.df = self.df[self.df['price'] > 0]
        
        # Reset index
        self.df = self.df.reset_index(drop=True)
    
    def _engineer_features(self):
        """Create features for modeling."""
        # Day of week (one-hot)
        day_dummies = pd.get_dummies(self.df['weekday'], prefix='day')
        self.df = pd.concat([self.df, day_dummies], axis=1)
        
        # Month (seasonality)
        self.df['month'] = self.df['date'].dt.month
        month_dummies = pd.get_dummies(self.df['month'], prefix='month')
        self.df = pd.concat([self.df, month_dummies], axis=1)
        
        # Price features
        self.df['price_scaled'] = self.df['price'] / self.df['price'].median()
        
        # Identify feature columns (exclude target and metadata)
        self.feature_columns = ['price_scaled'] + \
                               [col for col in self.df.columns if col.startswith('day_')] + \
                               [col for col in self.df.columns if col.startswith('month_')]
    
    def _train_model(self):
        """Train logistic regression model for occupancy prediction."""
        X = self.df[self.feature_columns].values
        y = self.df['occupied'].values
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        self.model = LogisticRegression(
            max_iter=1000,
            random_state=42,
            class_weight='balanced'
        )
        self.model.fit(X_scaled, y)
        
        # Calculate AUC for diagnostics
        y_pred_proba = self.model.predict_proba(X_scaled)[:, 1]
        try:
            self.auc = roc_auc_score(y, y_pred_proba)
        except:
            self.auc = 0.5
    
    def _optimize_price(self) -> Dict[str, Any]:
        """Find revenue-maximizing price and safe range."""
        current_median = self.df['price'].median()
        
        # Create candidate prices
        min_candidate = current_median * 0.7
        max_candidate = current_median * 1.4
        candidates = np.arange(
            max(10, min_candidate),
            max_candidate + 1,
            step=max(1, int(current_median * 0.02))  # 2% steps
        )
        
        # Simulate expected revenue for each price
        revenues = []
        occupancies = []
        
        for price in candidates:
            avg_occupancy = self._predict_avg_occupancy(price)
            expected_revenue = price * avg_occupancy
            revenues.append(expected_revenue)
            occupancies.append(avg_occupancy)
        
        revenues = np.array(revenues)
        occupancies = np.array(occupancies)
        
        # Find optimal price
        optimal_idx = np.argmax(revenues)
        recommended_price = float(candidates[optimal_idx])
        max_revenue = revenues[optimal_idx]
        
        # Find safe range (97% of max revenue)
        safe_threshold = max_revenue * 0.97
        safe_indices = np.where(revenues >= safe_threshold)[0]
        
        safe_min = float(candidates[safe_indices[0]]) if len(safe_indices) > 0 else recommended_price * 0.9
        safe_max = float(candidates[safe_indices[-1]]) if len(safe_indices) > 0 else recommended_price * 1.1
        
        # Calculate uplift
        current_revenue = current_median * self._predict_avg_occupancy(current_median)
        uplift_percent = ((max_revenue - current_revenue) / current_revenue * 100) if current_revenue > 0 else 0
        
        return {
            'recommended_price': round(recommended_price, 2),
            'safe_min': round(safe_min, 2),
            'safe_max': round(safe_max, 2),
            'expected_uplift_percent': round(uplift_percent, 2),
            'current_median_price': round(current_median, 2),
            'auc': round(self.auc, 3),
            'candidates': candidates.tolist(),
            'revenues': revenues.tolist(),
            'occupancies': occupancies.tolist()
        }
    
    def _predict_avg_occupancy(self, price: float) -> float:
        """Predict average occupancy probability at given price."""
        # Create feature matrix with this price across all feature combinations
        base_features = self.df[self.feature_columns].copy()
        base_features['price_scaled'] = price / self.df['price'].median()
        
        X = base_features.values
        X_scaled = self.scaler.transform(X)
        
        # Predict occupancy probability
        occupancy_probs = self.model.predict_proba(X_scaled)[:, 1]
        
        # Return average
        return float(np.mean(occupancy_probs))
    
    def _generate_explanation(self) -> str:
        """Generate plain-English explanation."""
        current_median = self.df['price'].median()
        occupancy_rate = self.df['occupied'].mean()
        
        # Get price sensitivity
        low_price_occ = self._predict_avg_occupancy(current_median * 0.8)
        high_price_occ = self._predict_avg_occupancy(current_median * 1.2)
        
        elasticity = (high_price_occ - low_price_occ) / (0.4)  # Per 40% price change
        
        explanation_parts = []
        
        # Overall summary
        explanation_parts.append(
            f"Based on {len(self.df)} days of booking history, "
            f"your listing has an average occupancy rate of {occupancy_rate:.1%}."
        )
        
        # Price sensitivity
        if abs(elasticity) > 0.15:
            explanation_parts.append(
                f"Your listing shows significant price sensitivity: "
                f"a 20% price increase typically reduces occupancy by {abs(elasticity * 0.2):.1%}."
            )
        else:
            explanation_parts.append(
                "Your listing shows relatively low price sensitivity, "
                "suggesting you have room to adjust prices without major occupancy impact."
            )
        
        # Weekday patterns
        weekday_occupancy = {}
        for day in ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']:
            day_data = self.df[self.df['weekday'] == day]
            if len(day_data) > 0:
                weekday_occupancy[day] = day_data['occupied'].mean()
        
        if weekday_occupancy:
            best_day = max(weekday_occupancy.items(), key=lambda x: x[1])
            worst_day = min(weekday_occupancy.items(), key=lambda x: x[1])
            
            if best_day[1] - worst_day[1] > 0.2:
                explanation_parts.append(
                    f"Demand varies by day: {best_day[0]}s have the highest occupancy ({best_day[1]:.1%}), "
                    f"while {worst_day[0]}s are lowest ({worst_day[1]:.1%}). "
                    "Consider dynamic pricing by day of week."
                )
        
        # Recommendation rationale
        explanation_parts.append(
            "The recommended price balances occupancy and nightly rate to maximize your expected monthly revenue. "
            "The safe range indicates prices where you'll still achieve at least 97% of the optimal revenue."
        )
        
        return " ".join(explanation_parts)
    
    def _prepare_chart_data(self) -> Dict[str, List]:
        """Prepare data for frontend charts."""
        current_median = self.df['price'].median()
        
        # Price vs Expected Revenue
        min_price = current_median * 0.7
        max_price = current_median * 1.4
        price_points = np.linspace(max(10, min_price), max_price, 20)
        
        revenue_data = []
        occupancy_data = []
        
        for price in price_points:
            occ = self._predict_avg_occupancy(price)
            rev = price * occ * 30  # Monthly revenue estimate
            
            revenue_data.append({
                'price': round(float(price), 2),
                'revenue': round(float(rev), 2)
            })
            
            occupancy_data.append({
                'price': round(float(price), 2),
                'occupancy': round(float(occ), 3)
            })
        
        # Historical data
        historical = self.df.groupby('date').agg({
            'price': 'first',
            'occupied': 'first'
        }).reset_index()
        
        historical_data = [
            {
                'date': row['date'].strftime('%Y-%m-%d'),
                'price': round(float(row['price']), 2),
                'occupied': int(row['occupied'])
            }
            for _, row in historical.head(90).iterrows()  # Last 90 days max
        ]
        
        return {
            'revenue_curve': revenue_data,
            'occupancy_curve': occupancy_data,
            'historical': historical_data
        }

