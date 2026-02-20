"""Main FastAPI application for OAuth2 Login System."""
from fastapi import FastAPI
from app.auth.router import router as auth_router


app = FastAPI(
    title="OAuth2 Login System",
    description="A complete OAuth2 authentication system with password and social login flows",
    version="1.0.0"
)

# Include routers
app.include_router(auth_router)


@app.get("/")
async def root():
    """Root endpoint.
    
    Returns:
        Welcome message and documentation link
    """
    return {
        "message": "OAuth2 Login System",
        "docs": "/docs"
    }
