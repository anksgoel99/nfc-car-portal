from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.tasks.scheduler import start_scheduler

# Updated imports to reflect new versioned route structure
from app.api.v1 import auth, activation, qr, profile, admin, public
from app.api.v1 import upload, payment 
from app.api.v1 import notifications


app = FastAPI()

# Start Scheduler
start_scheduler()

# CORS middleware setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include v1 API routers with proper prefixes
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(activation.router, prefix="/api/v1/activation", tags=["Activation"])
app.include_router(qr.router, prefix="/api/v1/admin/qr", tags=["QR Admin"])
app.include_router(profile.router, prefix="/api/v1/profile", tags=["Profile"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["Admin"])
app.include_router(upload.router, prefix="/api/v1/profile", tags=["Documents"])
app.include_router(public.router, prefix="/api/v1/public", tags=["Public"])
app.include_router(payment.router, prefix="/api/v1/public", tags=["Payment"])
app.include_router(notifications.router, prefix="/api/v1/profile", tags=["Notifications"])


