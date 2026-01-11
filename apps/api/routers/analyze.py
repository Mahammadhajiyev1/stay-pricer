from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from database import get_db
from services.csv_parser import CSVParser
from services.pricing_analyzer import PricingAnalyzer
from services.auth import check_rate_limit, check_analysis_quota, get_or_create_guest_user
from models import Analysis
from pydantic import BaseModel
from typing import Dict, Any, List
import io

router = APIRouter(prefix="/v1", tags=["analysis"])


class AnalysisResponse(BaseModel):
    analysis_id: str
    recommended_price: float
    safe_min: float
    safe_max: float
    expected_uplift_percent: float
    current_median_price: float
    explanation: str
    charts: Dict[str, List]
    model_diagnostics: Dict[str, Any]


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_pricing(
    file: UploadFile = File(...),
    request: Request = None,
    db: Session = Depends(get_db)
):
    """
    Analyze booking data and return pricing recommendations.
    Accepts CSV file in daily or booking format.
    """
    # Get client IP
    client_ip = request.client.host if request else "127.0.0.1"
    
    # Check rate limit
    allowed, message = check_rate_limit(db, client_ip, "analyze")
    if not allowed:
        raise HTTPException(status_code=429, detail=message)
    
    # Check analysis quota
    allowed, message = check_analysis_quota(db, client_ip)
    if not allowed:
        raise HTTPException(status_code=402, detail=message)
    
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="File must be a CSV")
    
    try:
        # Read file content
        content = await file.read()
        
        if len(content) == 0:
            raise HTTPException(status_code=400, detail="File is empty")
        
        # Parse CSV
        df = CSVParser.parse_csv(content)
        
        # Validate data quality
        valid, error_msg = CSVParser.validate_data(df)
        if not valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Run analysis
        analyzer = PricingAnalyzer(df)
        results = analyzer.analyze()
        
        # Get or create user
        user = get_or_create_guest_user(db, client_ip)
        
        # Store analysis
        from services.auth import hash_ip
        analysis = Analysis(
            user_id=user.id,
            ip_hash=hash_ip(client_ip),
            input_summary={
                'rows': len(df),
                'date_range': {
                    'start': df['date'].min().strftime('%Y-%m-%d'),
                    'end': df['date'].max().strftime('%Y-%m-%d')
                },
                'occupancy_rate': float(df['occupied'].mean()),
                'median_price': float(df['price'].median())
            },
            output=results
        )
        db.add(analysis)
        db.commit()
        db.refresh(analysis)
        
        # Return results with analysis ID
        return {
            'analysis_id': analysis.id,
            **results
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/analysis/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(
    analysis_id: str,
    db: Session = Depends(get_db)
):
    """Get a previously run analysis by ID."""
    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    return {
        'analysis_id': analysis.id,
        **analysis.output
    }


@router.get("/template")
async def get_csv_template():
    """Download CSV template."""
    template_content = """date,price,occupied
2024-01-01,150,1
2024-01-02,150,0
2024-01-03,150,1
2024-01-04,175,1
2024-01-05,175,0
2024-01-06,200,1
2024-01-07,200,1

# Or use booking format:
# check_in,check_out,nightly_price
# 2024-01-01,2024-01-03,150
# 2024-01-05,2024-01-07,175
"""
    
    from fastapi.responses import Response
    return Response(
        content=template_content,
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=pricepilot_template.csv"
        }
    )

