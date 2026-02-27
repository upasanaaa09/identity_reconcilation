from fastapi import FastAPI
from mangum import Mangum
from app.core.database import engine, Base
from app.routes import router

# Create tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Identity Reconciliation API",
    description="Service for identifying and linking customer contacts",
    version="1.0.0",
)

# Include routes
app.include_router(router)


@app.get("/health", tags=["health"])
def health_check():
    """Health check endpoint"""
    return {"status": "ok"}


# Vercel serverless handler
handler = Mangum(app)

# Local development
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
