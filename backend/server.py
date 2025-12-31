from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr, validator
from typing import List, Optional
import uuid
from datetime import datetime, timezone


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# MongoDB connection - use environment variable with fallback for Emergent managed MongoDB
mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
db_name = os.environ.get('DB_NAME', 'charming_creations')

client = None
db = None

try:
    # Detect if using Atlas (external) or local (Emergent managed) MongoDB
    is_atlas = 'mongodb+srv' in mongo_url or 'mongodb.net' in mongo_url
    
    logger.info(f"Connecting to {'Atlas' if is_atlas else 'local'} MongoDB...")
    
    # Configure MongoDB client with appropriate settings
    client_options = {
        'serverSelectionTimeoutMS': 10000,
        'connectTimeoutMS': 10000,
        'socketTimeoutMS': 10000,
        'retryWrites': True,
    }
    
    # Only add Atlas-specific settings if using Atlas
    if is_atlas:
        client_options['tls'] = True
        client_options['w'] = 'majority'
    
    client = AsyncIOMotorClient(mongo_url, **client_options)
    db = client[db_name]
    logger.info(f"MongoDB connection initiated to database: {db_name}")
except Exception as e:
    logger.error(f"Failed to connect to MongoDB: {e}")
    logger.warning("Application will start without database connection")
    # Don't fail startup, let health check pass
    client = None
    db = None

# Create the main app without a prefix
app = FastAPI(title="Charming Creations API", version="1.0.0")

# Add startup event logging
@app.on_event("startup")
async def startup_event():
    logger.info("=== Charming Creations Backend Starting ===")
    logger.info(f"Health check endpoint available at: /health")
    logger.info(f"Readiness check endpoint available at: /readiness")
    logger.info(f"API endpoints available at: /api/*")
    logger.info("=== Startup Complete ===")

# Root endpoint to handle probes
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "charming-creations-backend",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "readiness": "/readiness",
            "api": "/api"
        }
    }

# Health check endpoints - Available at both root AND /api for Kubernetes compatibility
# Root level for internal probes, /api prefix for external access through ingress

@app.get("/health")
async def health_check():
    """Health check endpoint for internal Kubernetes probes."""
    return await _health_check()

@app.get("/readiness")
async def readiness_check():
    """Readiness check for internal Kubernetes probes."""
    return await _readiness_check()

@app.get("/ready")
async def ready_check():
    """Alternative readiness endpoint."""
    return await _readiness_check()

async def _health_check():
    """Shared health check logic."""
    health_status = {
        "status": "healthy",
        "service": "charming-creations-backend",
        "version": "1.0.0"
    }
    
    # Optional: Check MongoDB connection (don't fail if DB is down, just report)
    if client is not None:
        try:
            await client.admin.command('ping')
            health_status["database"] = "connected"
        except Exception as e:
            logger.warning(f"MongoDB health check failed: {e}")
            health_status["database"] = "disconnected"
            # Still return 200 OK - service is running even if DB is temporarily down
    else:
        health_status["database"] = "not_configured"
    
    return health_status

async def _readiness_check():
    """Shared readiness check logic."""
    if client is None:
        raise HTTPException(status_code=503, detail="Database not configured")
    
    try:
        await client.admin.command('ping')
        return {"status": "ready", "service": "charming-creations-backend"}
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        raise HTTPException(status_code=503, detail="Service not ready")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")  # Ignore MongoDB's _id field
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str

# Newsletter Models
class NewsletterSubscribe(BaseModel):
    email: EmailStr

class NewsletterSubscriber(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    subscribed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "active"

# Contact Form Models
class ContactForm(BaseModel):
    name: str
    email: EmailStr
    subject: str
    message: str
    
    @validator('name', 'subject', 'message')
    def not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Field cannot be empty')
        return v.strip()

class ContactInquiry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: EmailStr
    subject: str
    message: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "new"

# Health check endpoints under /api for external access through Kubernetes ingress
@api_router.get("/health")
async def api_health_check():
    """Health check endpoint accessible via /api/health for Kubernetes probes."""
    return await _health_check()

@api_router.get("/ready")
async def api_ready_check():
    """Readiness endpoint accessible via /api/ready for Kubernetes probes."""
    return await _readiness_check()

@api_router.get("/readiness")
async def api_readiness_check():
    """Alternative readiness endpoint accessible via /api/readiness."""
    return await _readiness_check()

# Add your routes to the router instead of directly to app
@api_router.get("/")
async def api_root():
    return {"message": "Hello World"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    
    # Convert to dict and serialize datetime to ISO string for MongoDB
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    _ = await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    # Exclude MongoDB's _id field from the query results
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    
    # Convert ISO string timestamps back to datetime objects
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    
    return status_checks

# Newsletter Routes
@api_router.post("/newsletter/subscribe")
async def subscribe_newsletter(data: NewsletterSubscribe):
    if db is None:
        raise HTTPException(status_code=503, detail="Database service unavailable")
    
    try:
        # Check if email already exists
        existing = await db.newsletter_subscribers.find_one({"email": data.email})
        if existing:
            raise HTTPException(status_code=400, detail="This email is already subscribed.")
        
        # Create new subscriber
        subscriber = NewsletterSubscriber(email=data.email)
        doc = subscriber.model_dump()
        doc['subscribed_at'] = doc['subscribed_at'].isoformat()
        
        await db.newsletter_subscribers.insert_one(doc)
        
        return {"success": True, "message": "Thank you for subscribing!"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Newsletter subscription error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to process subscription")

@api_router.get("/newsletter/subscribers")
async def get_subscribers():
    if db is None:
        raise HTTPException(status_code=503, detail="Database service unavailable")
    
    try:
        subscribers = await db.newsletter_subscribers.find({"status": "active"}, {"_id": 0}).to_list(1000)
        return {"count": len(subscribers), "subscribers": subscribers}
    except Exception as e:
        logger.error(f"Error fetching subscribers: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch subscribers")

# Contact Form Routes
@api_router.post("/contact")
async def submit_contact_form(data: ContactForm):
    if db is None:
        raise HTTPException(status_code=503, detail="Database service unavailable")
    
    try:
        # Create contact inquiry
        inquiry = ContactInquiry(
            name=data.name,
            email=data.email,
            subject=data.subject,
            message=data.message
        )
        doc = inquiry.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        
        await db.contact_inquiries.insert_one(doc)
        
        return {"success": True, "message": "Thank you for contacting us! We'll get back to you soon."}
    except Exception as e:
        logger.error(f"Contact form submission error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to submit contact form")

@api_router.get("/contact/inquiries")
async def get_inquiries():
    if db is None:
        raise HTTPException(status_code=503, detail="Database service unavailable")
    
    try:
        inquiries = await db.contact_inquiries.find({}, {"_id": 0}).sort("created_at", -1).to_list(100)
        return {"count": len(inquiries), "inquiries": inquiries}
    except Exception as e:
        logger.error(f"Error fetching inquiries: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch inquiries")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()