from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import analyze, billing, auth
from config import settings

app = FastAPI(
    title="StayPricer API",
    description="AI-powered pricing recommendations for Airbnb hosts",
    version="0.1.0"
)

# CORS
origins = settings.cors_origins.split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(analyze.router)
app.include_router(billing.router)
app.include_router(auth.router)


@app.get("/")
async def root():
    return {
        "message": "StayPricer API",
        "version": "0.1.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

