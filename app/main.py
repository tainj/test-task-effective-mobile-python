from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.endpoints import auth
from app.api.endpoints import roles
from app.api.endpoints import rules
from app.api.endpoints import items
from app.api.endpoints import orders

app = FastAPI(
    title="RBAC Authentication & Authorization System",
    version="1.0.0",
    description="Custom authentication and role-based access control API",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include auth router
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(roles.router)
app.include_router(rules.router)
app.include_router(items.router)
app.include_router(orders.router)


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/")
def root():
    """Root endpoint."""
    return {"message": "Welcome to RBAC Authentication & Authorization System API"}
