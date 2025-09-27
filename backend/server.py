from fastapi import FastAPI, APIRouter, HTTPException, Request
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
import uuid
from datetime import datetime, timezone, date, timedelta
import random
from enum import Enum
import math
import razorpay
import json

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Razorpay client initialization
razorpay_client = razorpay.Client(auth=(
    os.environ.get('RAZORPAY_KEY_ID', 'rzp_test_1234567890123456'),
    os.environ.get('RAZORPAY_KEY_SECRET', 'test_secret_key_1234567890')
))

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Enums and Models
class SeasonPreference(str, Enum):
    SPRING = "spring"
    SUMMER = "summer" 
    FALL = "fall"
    WINTER = "winter"

class PreferenceLevel(str, Enum):
    MUST_HAVE = "must_have"
    PREFER = "prefer"
    NEUTRAL = "neutral"
    AVOID = "avoid"

class OwnershipShare(str, Enum):
    ONE_EIGHTH = "1/8"
    ONE_FOURTH = "1/4"
    ONE_THIRD = "1/3"
    ONE_HALF = "1/2"

class PropertyType(str, Enum):
    OCEANFRONT_VILLA = "oceanfront_villa"
    MOUNTAIN_RETREAT = "mountain_retreat"
    BACKWATER_RESORT = "backwater_resort"
    HILL_STATION_COTTAGE = "hill_station_cottage"

class SwapStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"

class SwapType(str, Enum):
    OFFER_DAYS = "offer_days"        # Owner offering their days to others
    REQUEST_DAYS = "request_days"    # Owner requesting available days
    DIRECT_SWAP = "direct_swap"      # Two owners directly swapping dates

# IoT and Maintenance Models
class SensorType(str, Enum):
    HVAC_TEMPERATURE = "hvac_temperature"
    HVAC_RUNTIME = "hvac_runtime"
    HUMIDITY = "humidity"
    WATER_PRESSURE = "water_pressure"
    WATER_LEAK = "water_leak"
    SECURITY_ACCESS = "security_access"
    AIR_QUALITY = "air_quality"
    ENERGY_USAGE = "energy_usage"
    SMOKE_DETECTOR = "smoke_detector"
    CARBON_MONOXIDE = "carbon_monoxide"

class AlertPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class AlertStatus(str, Enum):
    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    SCHEDULED = "scheduled"

class MaintenanceType(str, Enum):
    PREVENTIVE = "preventive"
    CORRECTIVE = "corrective"
    EMERGENCY = "emergency"
    INSPECTION = "inspection"

# Smart Pricing Models
class MarketTrend(str, Enum):
    RISING = "rising"
    STABLE = "stable"
    DECLINING = "declining"

class InvestmentRisk(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

# Payment Models
class PaymentStatus(str, Enum):
    CREATED = "created"
    ATTEMPTED = "attempted"
    PAID = "paid"
    FAILED = "failed"
    PARTIALLY_PAID = "partially_paid"
    REFUNDED = "refunded"

class PaymentMethod(str, Enum):
    UPI = "upi"
    CARD = "card"
    NETBANKING = "netbanking"
    WALLET = "wallet"

class TransactionType(str, Enum):
    PROPERTY_PURCHASE = "property_purchase"
    MAINTENANCE_FEE = "maintenance_fee"
    BOOKING_DEPOSIT = "booking_deposit"
    REFUND = "refund"

class MarketData(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    location: str
    property_type: PropertyType
    avg_property_value: float  # In INR
    avg_rental_rate_daily: float  # In INR
    market_trend: MarketTrend
    appreciation_rate_annual: float  # percentage
    tourism_index: float  # 0-100
    demand_score: float  # 0-100
    last_updated: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ShareValuation(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    property_id: str
    ownership_share: OwnershipShare
    current_market_value: float  # In INR
    recommended_price: float  # In INR
    price_per_day: float  # In INR
    annual_roi_estimate: float  # percentage
    investment_risk: InvestmentRisk
    market_factors: Dict[str, float]
    valuation_date: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class InvestmentPerformance(BaseModel):
    property_id: str
    owner_id: str
    ownership_share: OwnershipShare
    initial_investment: float  # In INR
    current_value: float  # In INR
    total_return: float  # In INR
    annual_roi: float
    days_used_ytd: int
    cost_per_day_actual: float  # In INR
    market_appreciation: float
    rental_income_potential: float  # In INR

class PricingRequest(BaseModel):
    property_id: str
    ownership_share: OwnershipShare
    target_roi: Optional[float] = None

# Payment Models
class PaymentOrder(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    razorpay_order_id: str
    property_id: str
    owner_id: str
    transaction_type: TransactionType
    amount: int  # Amount in paise (₹1 = 100 paise)
    currency: str = "INR"
    status: PaymentStatus = PaymentStatus.CREATED
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: Optional[Dict[str, Any]] = None

class PaymentOrderRequest(BaseModel):
    property_id: str
    owner_id: str
    transaction_type: TransactionType
    amount: float  # Amount in INR (will be converted to paise)
    metadata: Optional[Dict[str, Any]] = None

class PaymentTransaction(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    order_id: str  # Reference to PaymentOrder
    razorpay_payment_id: Optional[str] = None
    method: Optional[PaymentMethod] = None
    status: PaymentStatus
    amount_paid: Optional[int] = None  # Amount in paise
    fee: Optional[int] = None  # Razorpay fee in paise
    tax: Optional[int] = None  # Tax in paise
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    captured_at: Optional[datetime] = None
    failure_reason: Optional[str] = None

class PaymentWebhookEvent(BaseModel):
    event: str
    payment_id: Optional[str] = None
    order_id: Optional[str] = None
    signature: str
    payload: Dict[str, Any]
    processed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class SensorReading(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    property_id: str
    sensor_type: SensorType
    sensor_location: str  # e.g., "Living Room", "Master Bedroom", "Pool Area"
    value: float
    unit: str  # e.g., "°C", "%", "bar", "ppm"
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    is_normal: bool = True
    
class SensorReadingCreate(BaseModel):
    property_id: str
    sensor_type: SensorType
    sensor_location: str
    value: float
    unit: str

class MaintenanceAlert(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    property_id: str
    sensor_type: Optional[SensorType] = None
    alert_type: str  # e.g., "AC Filter Replacement", "Water Leak Detected"
    priority: AlertPriority
    status: AlertStatus = AlertStatus.ACTIVE
    message: str
    recommended_action: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    maintenance_due_date: Optional[datetime] = None
    estimated_cost: Optional[float] = None  # In INR
    
class PropertyHealthStatus(BaseModel):
    property_id: str
    overall_health_score: float  # 0-100
    last_updated: datetime
    system_status: Dict[str, str]  # {system_name: status}
    active_alerts_count: int
    maintenance_items_due: int
    energy_efficiency_score: float
    predicted_issues: List[str]

class Owner(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: str
    ownership_share: OwnershipShare
    season_preferences: Dict[SeasonPreference, PreferenceLevel]
    holiday_preferences: Dict[str, PreferenceLevel]
    special_dates: List[str] = []  # ISO date strings
    
class PropertyCreate(BaseModel):
    name: str
    location: str
    description: str
    property_type: PropertyType
    image_url: str
    amenities: List[str] = []
    max_occupancy: int = 8
    
class Property(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    location: str
    description: str
    property_type: PropertyType
    image_url: str
    amenities: List[str] = []
    max_occupancy: int = 8
    owners: List[Owner] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
class ScheduleEntry(BaseModel):
    date: str  # ISO date string
    owner_id: str
    owner_name: str
    is_peak_season: bool = False
    is_holiday: bool = False
    is_available_for_swap: bool = False
    swap_offered_by: Optional[str] = None  # Owner who offered this day for swap

class OptimizedSchedule(BaseModel):
    property_id: str
    year: int
    schedule: List[ScheduleEntry]
    conflict_resolution_score: float
    peak_week_distribution: Dict[str, int]
    optimization_summary: Dict[str, Any]

class ScheduleRequest(BaseModel):
    property_id: str
    year: int = Field(default_factory=lambda: datetime.now().year)

class OwnerCreate(BaseModel):
    name: str
    email: str
    ownership_share: OwnershipShare
    season_preferences: Dict[SeasonPreference, PreferenceLevel]
    holiday_preferences: Dict[str, PreferenceLevel]
    special_dates: List[str] = []

# Swap Models
class SwapOfferCreate(BaseModel):
    property_id: str
    dates: List[str]  # ISO date strings
    reason: Optional[str] = None
    preferences: Optional[Dict[str, Any]] = None  # Who can request these days

class SwapOffer(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    property_id: str
    offering_owner_id: str
    offering_owner_name: str
    dates: List[str]
    reason: Optional[str] = None
    preferences: Optional[Dict[str, Any]] = None
    status: SwapStatus = SwapStatus.PENDING
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    expires_at: Optional[datetime] = None

class SwapRequest(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    property_id: str
    requesting_owner_id: str
    requesting_owner_name: str
    swap_offer_id: str
    requested_dates: List[str]
    message: Optional[str] = None
    status: SwapStatus = SwapStatus.PENDING
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    responded_at: Optional[datetime] = None

class SwapRequestCreate(BaseModel):
    swap_offer_id: str
    requested_dates: List[str]
    message: Optional[str] = None

class SwapApproval(BaseModel):
    approve: bool
    message: Optional[str] = None

class AvailableDay(BaseModel):
    date: str
    offering_owner_id: str
    offering_owner_name: str
    is_peak_season: bool
    is_holiday: bool
    offer_id: str
    reason: Optional[str] = None

# Initialize sample properties data with Indian locations and INR pricing
SAMPLE_PROPERTIES = [
    {
        "id": "prop_azure_villa",
        "name": "Azure Villa Goa",
        "location": "Candolim Beach, North Goa",
        "description": "Luxury oceanfront villa with private beach access, infinity pool, and panoramic Arabian Sea views. Perfect blend of Portuguese architecture and modern amenities.",
        "property_type": "oceanfront_villa",
        "image_url": "https://images.unsplash.com/photo-1512917774080-9991f1c4c750",
        "amenities": ["Private Beach Access", "Infinity Pool", "Sea Views", "Portuguese Architecture", "Home Theater", "Chef's Kitchen"],
        "max_occupancy": 12,
        "market_value": 120000000,  # ₹12 Cr total property value
        "owners": [
            {
                "id": "owner_priya",
                "name": "Priya Sharma",
                "email": "priya.sharma@email.com",
                "ownership_share": "1/8",
                "initial_investment": 18000000,  # ₹1.8 Cr for 1/8 share
                "purchase_date": "2023-01-15",
                "season_preferences": {
                    "spring": "prefer",
                    "summer": "avoid",  # Hot in Goa
                    "fall": "must_have",  # Post-monsoon
                    "winter": "must_have"  # Peak season
                },
                "holiday_preferences": {
                    "Diwali": "must_have",
                    "Christmas": "prefer",
                    "New Year": "prefer",
                    "Holi": "neutral",
                    "Dussehra": "prefer"
                },
                "special_dates": ["2024-11-15", "2024-12-20"]
            },
            {
                "id": "owner_rahul", 
                "name": "Rahul Mehta",
                "email": "rahul.mehta@email.com",
                "ownership_share": "1/8",
                "initial_investment": 17500000,  # ₹1.75 Cr
                "purchase_date": "2023-03-20",
                "season_preferences": {
                    "spring": "prefer",
                    "summer": "avoid", 
                    "fall": "prefer",
                    "winter": "must_have"
                },
                "holiday_preferences": {
                    "Diwali": "prefer",
                    "Christmas": "must_have",
                    "New Year": "must_have",
                    "Holi": "prefer",
                    "Dussehra": "neutral"
                },
                "special_dates": ["2024-12-25", "2024-01-01"]
            },
            {
                "id": "owner_anjali",
                "name": "Anjali Patel",
                "email": "anjali.patel@email.com",
                "ownership_share": "1/4",
                "initial_investment": 32000000,  # ₹3.2 Cr
                "purchase_date": "2022-11-10",
                "season_preferences": {
                    "spring": "must_have",
                    "summer": "avoid",
                    "fall": "prefer",
                    "winter": "prefer"
                },
                "holiday_preferences": {
                    "Diwali": "must_have",
                    "Christmas": "prefer",
                    "New Year": "neutral",
                    "Holi": "must_have",
                    "Dussehra": "prefer"
                },
                "special_dates": ["2024-03-15", "2024-10-25"]
            },
            {
                "id": "owner_vikram",
                "name": "Vikram Singh",
                "email": "vikram.singh@email.com",
                "ownership_share": "1/4",
                "initial_investment": 31000000,  # ₹3.1 Cr
                "purchase_date": "2023-02-28",
                "season_preferences": {
                    "spring": "neutral",
                    "summer": "avoid",
                    "fall": "prefer", 
                    "winter": "must_have"
                },
                "holiday_preferences": {
                    "Diwali": "prefer",
                    "Christmas": "neutral",
                    "New Year": "prefer",
                    "Holi": "prefer",
                    "Dussehra": "must_have"
                },
                "special_dates": ["2024-12-31", "2024-01-15"]
            },
            {
                "id": "owner_kavya",
                "name": "Kavya Reddy",
                "email": "kavya.reddy@email.com",
                "ownership_share": "1/4",
                "initial_investment": 30000000,  # ₹3 Cr
                "purchase_date": "2023-05-15",
                "season_preferences": {
                    "spring": "prefer",
                    "summer": "avoid",
                    "fall": "must_have",
                    "winter": "prefer"
                },
                "holiday_preferences": {
                    "Diwali": "must_have",
                    "Christmas": "prefer",
                    "New Year": "prefer",
                    "Holi": "prefer",
                    "Dussehra": "must_have"
                },
                "special_dates": ["2024-11-01", "2024-12-15"]
            }
        ]
    },
    {
        "id": "prop_himalayas_retreat",
        "name": "Himalayan Heights Retreat",
        "location": "Manali, Himachal Pradesh",
        "description": "Luxury mountain resort with panoramic Himalayan views, ski access, and authentic Himachali architecture. Perfect for adventure enthusiasts and nature lovers.",
        "property_type": "mountain_retreat",
        "image_url": "https://images.unsplash.com/photo-1601565005354-4f3a983ea0c1",
        "amenities": ["Himalayan Views", "Ski Access", "Hot Tub", "Fireplace", "Adventure Sports", "Local Cuisine"],
        "max_occupancy": 10,
        "market_value": 80000000,  # ₹8 Cr
        "owners": [
            {
                "id": "owner_arjun",
                "name": "Arjun Khanna",
                "email": "arjun.khanna@email.com",
                "ownership_share": "1/4",
                "initial_investment": 19000000,  # ₹1.9 Cr
                "purchase_date": "2023-01-10",
                "season_preferences": {
                    "spring": "prefer",
                    "summer": "must_have",  # Best weather
                    "fall": "prefer",
                    "winter": "must_have"  # Snow season
                },
                "holiday_preferences": {
                    "Diwali": "prefer",
                    "Christmas": "must_have",
                    "New Year": "must_have",
                    "Holi": "prefer",
                    "Dussehra": "neutral"
                },
                "special_dates": ["2024-12-26", "2024-01-02"]
            },
            {
                "id": "owner_shreya",
                "name": "Shreya Agarwal",
                "email": "shreya.agarwal@email.com",
                "ownership_share": "1/4",
                "initial_investment": 20500000,  # ₹2.05 Cr
                "purchase_date": "2023-06-20",
                "season_preferences": {
                    "spring": "prefer",
                    "summer": "must_have",
                    "fall": "prefer",
                    "winter": "neutral"
                },
                "holiday_preferences": {
                    "Diwali": "must_have",
                    "Christmas": "prefer",
                    "New Year": "prefer",
                    "Holi": "must_have",
                    "Dussehra": "prefer"
                },
                "special_dates": ["2024-07-15", "2024-08-15"]
            },
            {
                "id": "owner_karan",
                "name": "Karan Malhotra",
                "email": "karan.malhotra@email.com",
                "ownership_share": "1/4",
                "initial_investment": 19800000,  # ₹1.98 Cr
                "purchase_date": "2023-04-05",
                "season_preferences": {
                    "spring": "must_have",
                    "summer": "prefer",
                    "fall": "must_have",
                    "winter": "avoid"  # Too cold
                },
                "holiday_preferences": {
                    "Diwali": "neutral",
                    "Christmas": "neutral",
                    "New Year": "neutral",
                    "Holi": "must_have",
                    "Dussehra": "prefer"
                },
                "special_dates": ["2024-03-10", "2024-10-01"]
            },
            {
                "id": "owner_meera",
                "name": "Meera Joshi",
                "email": "meera.joshi@email.com",
                "ownership_share": "1/4",
                "initial_investment": 20200000,  # ₹2.02 Cr
                "purchase_date": "2023-08-12",
                "season_preferences": {
                    "spring": "prefer",
                    "summer": "neutral",
                    "fall": "prefer",
                    "winter": "must_have"
                },
                "holiday_preferences": {
                    "Diwali": "must_have",
                    "Christmas": "must_have",
                    "New Year": "prefer",
                    "Holi": "prefer",
                    "Dussehra": "must_have"
                },
                "special_dates": ["2024-11-28", "2024-12-15"]
            }
        ]
    },
    {
        "id": "prop_kerala_backwaters",
        "name": "Kerala Backwater Bliss",
        "location": "Kumarakom, Kerala",
        "description": "Exquisite backwater resort with traditional Kerala architecture, private lagoon access, and Ayurvedic spa. Immerse in God's Own Country serenity.",
        "property_type": "backwater_resort",
        "image_url": "https://images.unsplash.com/photo-1568115286680-d203e08a8be6",
        "amenities": ["Backwater Views", "Private Lagoon", "Ayurvedic Spa", "Traditional Architecture", "Boat Access", "Local Cuisine"],
        "max_occupancy": 8,
        "market_value": 95000000,  # ₹9.5 Cr
        "owners": [
            {
                "id": "owner_aditya",
                "name": "Aditya Nair",
                "email": "aditya.nair@email.com",
                "ownership_share": "1/3",
                "initial_investment": 32500000,  # ₹3.25 Cr
                "purchase_date": "2022-10-15",
                "season_preferences": {
                    "spring": "must_have",
                    "summer": "avoid",  # Too humid
                    "fall": "prefer",
                    "winter": "must_have"  # Best weather
                },
                "holiday_preferences": {
                    "Diwali": "prefer",
                    "Christmas": "must_have",
                    "New Year": "prefer",
                    "Holi": "prefer",
                    "Onam": "must_have"
                },
                "special_dates": ["2024-04-20", "2024-09-15"]
            },
            {
                "id": "owner_divya",
                "name": "Divya Menon",
                "email": "divya.menon@email.com",
                "ownership_share": "1/3",
                "initial_investment": 33000000,  # ₹3.3 Cr
                "purchase_date": "2023-01-22",
                "season_preferences": {
                    "spring": "prefer",
                    "summer": "avoid",
                    "fall": "prefer",
                    "winter": "must_have"
                },
                "holiday_preferences": {
                    "Diwali": "neutral",
                    "Christmas": "prefer",
                    "New Year": "must_have",
                    "Holi": "neutral",
                    "Onam": "must_have"
                },
                "special_dates": ["2024-12-31", "2024-01-15"]
            },
            {
                "id": "owner_sameer",
                "name": "Sameer Pillai",
                "email": "sameer.pillai@email.com",
                "ownership_share": "1/3",
                "initial_investment": 31800000,  # ₹3.18 Cr
                "purchase_date": "2023-03-08",
                "season_preferences": {
                    "spring": "neutral",
                    "summer": "avoid",
                    "fall": "must_have",
                    "winter": "prefer"
                },
                "holiday_preferences": {
                    "Diwali": "prefer",
                    "Christmas": "prefer",
                    "New Year": "neutral",
                    "Holi": "prefer",
                    "Onam": "must_have"
                },
                "special_dates": ["2024-06-15", "2024-09-01"]
            }
        ]
    }
]

# Market data for Indian luxury vacation home markets
MARKET_DATA = [
    {
        "id": "market_goa",
        "location": "North Goa, India",
        "property_type": "oceanfront_villa",
        "avg_property_value": 120000000,  # ₹12 Cr
        "avg_rental_rate_daily": 45000,  # ₹45,000 per day
        "market_trend": "rising",
        "appreciation_rate_annual": 12.5,  # Higher growth in India
        "tourism_index": 95,
        "demand_score": 92
    },
    {
        "id": "market_himachal",
        "location": "Manali, Himachal Pradesh", 
        "property_type": "mountain_retreat",
        "avg_property_value": 80000000,  # ₹8 Cr
        "avg_rental_rate_daily": 35000,  # ₹35,000 per day
        "market_trend": "stable",
        "appreciation_rate_annual": 10.2,
        "tourism_index": 88,
        "demand_score": 85
    },
    {
        "id": "market_kerala",
        "location": "Kumarakom, Kerala",
        "property_type": "backwater_resort", 
        "avg_property_value": 95000000,  # ₹9.5 Cr
        "avg_rental_rate_daily": 42000,  # ₹42,000 per day
        "market_trend": "rising",
        "appreciation_rate_annual": 11.8,
        "tourism_index": 90,
        "demand_score": 88
    }
]

# In-memory storage for swaps and IoT data (in production, this would be in MongoDB)
SWAP_OFFERS = []
SWAP_REQUESTS = []
SENSOR_READINGS = []
MAINTENANCE_ALERTS = []

def get_share_days(share: OwnershipShare) -> int:
    """Calculate annual days based on ownership share"""
    share_map = {
        "1/8": 45,  # ~6 weeks
        "1/4": 91,  # ~13 weeks  
        "1/3": 122, # ~17 weeks
        "1/2": 183  # ~26 weeks
    }
    return share_map.get(share, 45)

def get_share_fraction(share: OwnershipShare) -> float:
    """Convert ownership share to decimal fraction"""
    share_map = {
        "1/8": 0.125,
        "1/4": 0.25,
        "1/3": 0.333,
        "1/2": 0.5
    }
    return share_map.get(share, 0.125)

def is_peak_season(date_obj: date, property_type: PropertyType) -> bool:
    """Determine if a date is in peak season based on property type and Indian seasons"""
    month = date_obj.month
    
    # Different peak seasons based on Indian property type
    if property_type == PropertyType.MOUNTAIN_RETREAT:
        # Summer (Apr-Jun) and winter (Dec-Feb) for hill stations
        if month in [12, 1, 2, 4, 5, 6]:
            return True
    elif property_type == PropertyType.OCEANFRONT_VILLA:
        # Winter months for Goa (Oct-Mar)
        if month in [10, 11, 12, 1, 2, 3]:
            return True
    elif property_type in [PropertyType.BACKWATER_RESORT, PropertyType.HILL_STATION_COTTAGE]:
        # Winter and spring for Kerala/hill stations (Nov-Mar)
        if month in [11, 12, 1, 2, 3]:
            return True
    
    # Indian festival seasons are peak for all properties
    indian_festivals = get_indian_festival_dates(date_obj.year)
    for festival_date in indian_festivals.values():
        if isinstance(festival_date, list):
            for fd in festival_date:
                if abs((date_obj - fd).days) <= 3:  # 3 days around festival
                    return True
        else:
            if abs((date_obj - festival_date).days) <= 3:
                return True
    
    return False

def get_indian_festival_dates(year: int) -> Dict[str, date]:
    """Get major Indian festival dates for a given year"""
    return {
        "Diwali": date(year, 11, 12),  # Approximate 
        "Holi": date(year, 3, 14),
        "Dussehra": date(year, 10, 24),  # Approximate
        "Christmas": date(year, 12, 25),
        "New Year": date(year, 1, 1),
        "Onam": date(year, 9, 15)  # Kerala festival
    }

def get_holiday_dates(year: int) -> Dict[str, date]:
    """Get major holiday dates for a given year (keeping for compatibility)"""
    return get_indian_festival_dates(year)

def calculate_preference_score(owner: Dict, date_obj: date, holidays: Dict[str, date]) -> float:
    """Calculate preference score for owner on specific date"""
    score = 0.5  # Base neutral score
    
    # Season preference scoring
    month = date_obj.month
    if month in [3, 4, 5]:  # Spring
        season = "spring"
    elif month in [6, 7, 8, 9]:  # Summer + Monsoon
        season = "summer" 
    elif month in [10, 11]:  # Post-monsoon
        season = "fall"
    else:  # Winter
        season = "winter"
    
    season_pref = owner["season_preferences"].get(season, "neutral")
    if season_pref == "must_have":
        score += 0.4
    elif season_pref == "prefer":
        score += 0.2
    elif season_pref == "avoid":
        score -= 0.3
    
    # Holiday preference scoring
    for holiday, holiday_date in holidays.items():
        if abs((date_obj - holiday_date).days) <= 3:  # Within 3 days of holiday
            holiday_pref = owner["holiday_preferences"].get(holiday, "neutral")
            if holiday_pref == "must_have":
                score += 0.3
            elif holiday_pref == "prefer":
                score += 0.15
            elif holiday_pref == "avoid":
                score -= 0.25
    
    # Special dates bonus
    date_str = date_obj.isoformat()
    if date_str in owner.get("special_dates", []):
        score += 0.2
    
    return max(0, min(1, score))  # Clamp between 0 and 1

# Smart Pricing Functions
class SmartPricingEngine:
    def __init__(self):
        self.market_data = {md["id"]: md for md in MARKET_DATA}
    
    def calculate_share_valuation(self, property_id: str, ownership_share: OwnershipShare) -> ShareValuation:
        """Calculate current market valuation for a property share in Indian market"""
        
        # Find property
        prop = next((p for p in SAMPLE_PROPERTIES if p["id"] == property_id), None)
        if not prop:
            raise ValueError("Property not found")
        
        # Get market data
        market_data = None
        for md_key, md in self.market_data.items():
            if prop["location"].split(',')[0].lower() in md["location"].lower() and md["property_type"] == prop["property_type"]:
                market_data = md
                break
        
        if not market_data:
            # Use default market data
            market_data = {
                "avg_property_value": prop.get("market_value", 50000000),  # ₹5 Cr default
                "avg_rental_rate_daily": 30000,  # ₹30k default
                "market_trend": "stable",
                "appreciation_rate_annual": 10.0,
                "tourism_index": 75,
                "demand_score": 80
            }
        
        share_fraction = get_share_fraction(ownership_share)
        base_value = prop.get("market_value", market_data["avg_property_value"])
        
        # Calculate market factors for Indian market
        market_factors = {
            "location_premium": self._calculate_location_premium(prop["location"], market_data),
            "property_type_multiplier": self._calculate_property_type_multiplier(prop["property_type"]),
            "amenities_premium": self._calculate_amenities_premium(prop.get("amenities", [])),
            "demand_multiplier": market_data["demand_score"] / 100,
            "tourism_factor": market_data["tourism_index"] / 100,
            "market_trend_factor": self._get_trend_multiplier(market_data["market_trend"])
        }
        
        # Calculate adjusted value
        total_multiplier = 1.0
        for factor, value in market_factors.items():
            total_multiplier *= value
        
        current_market_value = base_value * share_fraction * total_multiplier
        
        # Calculate recommended pricing (add 10-20% markup for platform)
        markup_factor = random.uniform(1.10, 1.20)
        recommended_price = current_market_value * markup_factor
        
        # Calculate daily cost
        annual_days = get_share_days(ownership_share)
        price_per_day = recommended_price / annual_days if annual_days > 0 else 0
        
        # Estimate ROI based on rental potential and appreciation
        annual_rental_income = market_data["avg_rental_rate_daily"] * annual_days * 0.7  # 70% occupancy
        annual_appreciation = current_market_value * (market_data["appreciation_rate_annual"] / 100)
        total_annual_return = annual_rental_income + annual_appreciation
        annual_roi = (total_annual_return / current_market_value) * 100
        
        # Determine investment risk
        risk_score = self._calculate_investment_risk(market_data, market_factors)
        
        return ShareValuation(
            property_id=property_id,
            ownership_share=ownership_share,
            current_market_value=round(current_market_value, 2),
            recommended_price=round(recommended_price, 2),
            price_per_day=round(price_per_day, 2),
            annual_roi_estimate=round(annual_roi, 2),
            investment_risk=risk_score,
            market_factors=market_factors
        )
    
    def _calculate_location_premium(self, location: str, market_data: Dict) -> float:
        """Calculate location-based premium multiplier for Indian locations"""
        premium_locations = {
            "Goa": 1.3,
            "Kerala": 1.2,
            "Manali": 1.25,
            "Shimla": 1.2,
            "Ooty": 1.15,
            "Coorg": 1.18,
            "Rishikesh": 1.1
        }
        
        for loc, premium in premium_locations.items():
            if loc.lower() in location.lower():
                return premium
        
        return 1.0  # Base multiplier
    
    def _calculate_property_type_multiplier(self, property_type: PropertyType) -> float:
        """Calculate property type multiplier for Indian properties"""
        multipliers = {
            PropertyType.BACKWATER_RESORT: 1.25,  # Unique Kerala experience
            PropertyType.OCEANFRONT_VILLA: 1.2,   # Beach properties
            PropertyType.MOUNTAIN_RETREAT: 1.15,  # Hill stations
            PropertyType.HILL_STATION_COTTAGE: 1.1
        }
        return multipliers.get(property_type, 1.0)
    
    def _calculate_amenities_premium(self, amenities: List[str]) -> float:
        """Calculate amenities-based premium for Indian properties"""
        premium_amenities = {
            "Private Beach Access": 0.15,
            "Backwater Views": 0.12,
            "Himalayan Views": 0.18,
            "Ayurvedic Spa": 0.10,
            "Traditional Architecture": 0.08,
            "Adventure Sports": 0.06,
            "Local Cuisine": 0.05,
            "Boat Access": 0.08,
            "Ski Access": 0.15
        }
        
        total_premium = 0
        for amenity in amenities:
            if amenity in premium_amenities:
                total_premium += premium_amenities[amenity]
        
        return 1.0 + min(total_premium, 0.5)  # Cap at 50% premium
    
    def _get_trend_multiplier(self, trend: str) -> float:
        """Get market trend multiplier"""
        multipliers = {
            "rising": 1.15,  # Higher growth potential in India
            "stable": 1.0,
            "declining": 0.85
        }
        return multipliers.get(trend, 1.0)
    
    def _calculate_investment_risk(self, market_data: Dict, market_factors: Dict) -> InvestmentRisk:
        """Calculate investment risk level for Indian market"""
        
        risk_score = 0
        
        # Market trend factor
        if market_data["market_trend"] == "declining":
            risk_score += 2
        elif market_data["market_trend"] == "stable":
            risk_score += 1
        
        # Demand score factor
        if market_data["demand_score"] < 70:
            risk_score += 2
        elif market_data["demand_score"] < 85:
            risk_score += 1
        
        # Tourism index factor
        if market_data["tourism_index"] < 70:
            risk_score += 1
        
        # Location diversification
        if market_factors["location_premium"] > 1.25:
            risk_score += 1  # High premium locations can be more volatile
        
        if risk_score <= 2:
            return InvestmentRisk.LOW
        elif risk_score <= 4:
            return InvestmentRisk.MEDIUM
        else:
            return InvestmentRisk.HIGH
    
    def calculate_investment_performance(self, property_id: str, owner_id: str) -> InvestmentPerformance:
        """Calculate investment performance for a specific owner"""
        
        # Find property and owner
        prop = next((p for p in SAMPLE_PROPERTIES if p["id"] == property_id), None)
        if not prop:
            raise ValueError("Property not found")
        
        owner = next((o for o in prop["owners"] if o["id"] == owner_id), None)
        if not owner:
            raise ValueError("Owner not found")
        
        # Get current valuation
        current_valuation = self.calculate_share_valuation(property_id, owner["ownership_share"])
        
        # Calculate performance metrics
        initial_investment = owner.get("initial_investment", current_valuation.current_market_value * 0.85)
        current_value = current_valuation.current_market_value
        total_return = current_value - initial_investment
        
        # Calculate time-based ROI
        purchase_date = datetime.fromisoformat(owner.get("purchase_date", "2023-01-01"))
        years_held = (datetime.now() - purchase_date).days / 365.25
        annual_roi = (total_return / initial_investment) * 100 / max(years_held, 1)
        
        # Calculate usage metrics (mock data)
        annual_days = get_share_days(owner["ownership_share"])
        days_used_ytd = random.randint(int(annual_days * 0.6), annual_days)  # 60-100% usage
        cost_per_day_actual = initial_investment / (annual_days * max(years_held, 1))
        
        # Market appreciation component
        market_appreciation = (current_value - initial_investment) / initial_investment * 100
        
        # Rental income potential
        market_data = next((md for md in MARKET_DATA if prop["location"].split(',')[0].lower() in md["location"].lower()), MARKET_DATA[0])
        rental_income_potential = market_data["avg_rental_rate_daily"] * annual_days * 0.7
        
        return InvestmentPerformance(
            property_id=property_id,
            owner_id=owner_id,
            ownership_share=owner["ownership_share"],
            initial_investment=initial_investment,
            current_value=current_value,
            total_return=total_return,
            annual_roi=round(annual_roi, 2),
            days_used_ytd=days_used_ytd,
            cost_per_day_actual=round(cost_per_day_actual, 2),
            market_appreciation=round(market_appreciation, 2),
            rental_income_potential=round(rental_income_potential, 2)
        )

# IoT Sensor Functions (updated for Indian properties)
def generate_mock_sensor_reading(property_id: str, sensor_type: SensorType, location: str) -> SensorReading:
    """Generate realistic mock sensor data for Indian properties"""
    
    now = datetime.now(timezone.utc)
    
    # Define normal ranges and units for each sensor type (Indian standards)
    sensor_specs = {
        SensorType.HVAC_TEMPERATURE: {"range": (22, 26), "unit": "°C", "variation": 2},  # Celsius
        SensorType.HVAC_RUNTIME: {"range": (40, 70), "unit": "%", "variation": 10},
        SensorType.HUMIDITY: {"range": (50, 70), "unit": "%", "variation": 5},  # Higher humidity in India
        SensorType.WATER_PRESSURE: {"range": (2.5, 5.0), "unit": "bar", "variation": 0.5},  # Bar pressure
        SensorType.WATER_LEAK: {"range": (0, 0), "unit": "detected", "variation": 0},
        SensorType.AIR_QUALITY: {"range": (50, 150), "unit": "AQI", "variation": 20},
        SensorType.ENERGY_USAGE: {"range": (15, 45), "unit": "kWh", "variation": 8},
        SensorType.SMOKE_DETECTOR: {"range": (0, 0), "unit": "ppm", "variation": 0},
        SensorType.CARBON_MONOXIDE: {"range": (0, 5), "unit": "ppm", "variation": 1}
    }
    
    spec = sensor_specs.get(sensor_type, {"range": (0, 100), "unit": "units", "variation": 10})
    
    # Generate value with some realistic variation
    base_value = (spec["range"][0] + spec["range"][1]) / 2
    variation = spec["variation"]
    
    # Add time-based patterns (e.g., higher AC usage during day in Indian climate)
    hour_factor = 1.0
    if sensor_type in [SensorType.HVAC_TEMPERATURE, SensorType.ENERGY_USAGE]:
        hour_factor = 0.8 + 0.4 * math.sin((now.hour - 6) * math.pi / 12)  # Peak midday
    
    value = base_value * hour_factor + random.uniform(-variation, variation)
    value = max(spec["range"][0], min(spec["range"][1] + variation * 2, value))
    
    # Occasionally generate anomalous readings for demonstration
    is_normal = True
    if random.random() < 0.05:  # 5% chance of anomaly
        if sensor_type == SensorType.WATER_LEAK:
            value = 1  # Leak detected
        elif sensor_type == SensorType.HVAC_TEMPERATURE:
            value = random.choice([32, 18])  # Too hot or cold
        elif sensor_type == SensorType.HUMIDITY:
            value = random.choice([85, 25])  # Too humid or dry
        elif sensor_type == SensorType.WATER_PRESSURE:
            value = random.choice([1.0, 6.5])  # Low or high pressure
        is_normal = False
    
    return SensorReading(
        property_id=property_id,
        sensor_type=sensor_type,
        sensor_location=location,
        value=round(value, 1),
        unit=spec["unit"],
        timestamp=now,
        is_normal=is_normal
    )

def analyze_sensor_reading(reading: SensorReading) -> Optional[MaintenanceAlert]:
    """Analyze sensor reading and generate maintenance alert if needed"""
    
    if reading.is_normal:
        return None
    
    # Define alert rules based on sensor type and value (updated for Indian standards)
    alert_rules = {
        SensorType.HVAC_TEMPERATURE: {
            "high": {"threshold": 30, "alert": "AC Overheating Detected", "priority": AlertPriority.HIGH,
                    "action": "Check AC system immediately - potential equipment failure"},
            "low": {"threshold": 18, "alert": "AC Underperforming", "priority": AlertPriority.MEDIUM,
                   "action": "Inspect thermostat settings and air filters"}
        },
        SensorType.HUMIDITY: {
            "high": {"threshold": 80, "alert": "High Humidity Alert", "priority": AlertPriority.MEDIUM,
                    "action": "Check ventilation system - mold risk prevention required"},
            "low": {"threshold": 30, "alert": "Low Humidity Warning", "priority": AlertPriority.LOW,
                   "action": "Consider humidification to prevent damage"}
        },
        SensorType.WATER_LEAK: {
            "detected": {"threshold": 0.5, "alert": "Water Leak Detected", "priority": AlertPriority.CRITICAL,
                        "action": "EMERGENCY: Shut off water main and contact plumber immediately"}
        },
        SensorType.WATER_PRESSURE: {
            "high": {"threshold": 6.0, "alert": "High Water Pressure", "priority": AlertPriority.MEDIUM,
                    "action": "Install pressure regulator to prevent pipe damage"},
            "low": {"threshold": 1.5, "alert": "Low Water Pressure", "priority": AlertPriority.MEDIUM,
                   "action": "Check for leaks or blockages in water system"}
        }
    }
    
    rules = alert_rules.get(reading.sensor_type, {})
    
    for condition, rule in rules.items():
        if condition == "high" and reading.value > rule["threshold"]:
            alert = rule
            break
        elif condition == "low" and reading.value < rule["threshold"]:
            alert = rule
            break
        elif condition == "detected" and reading.value >= rule["threshold"]:
            alert = rule
            break
    else:
        return None
    
    # Create maintenance alert
    maintenance_due = datetime.now(timezone.utc) + timedelta(days=1)
    if alert["priority"] == AlertPriority.CRITICAL:
        maintenance_due = datetime.now(timezone.utc) + timedelta(hours=2)
    
    return MaintenanceAlert(
        property_id=reading.property_id,
        sensor_type=reading.sensor_type,
        alert_type=alert["alert"],
        priority=alert["priority"],
        message=f"{alert['alert']} in {reading.sensor_location}: {reading.value} {reading.unit}",
        recommended_action=alert["action"],
        maintenance_due_date=maintenance_due,
        estimated_cost=random.uniform(5000, 50000) if alert["priority"] != AlertPriority.CRITICAL else random.uniform(15000, 100000)  # INR costs
    )

def calculate_property_health_score(property_id: str) -> PropertyHealthStatus:
    """Calculate overall property health score based on recent sensor data and alerts"""
    
    # Get recent sensor readings (last 24 hours)
    recent_cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
    recent_readings = []
    
    for r in SENSOR_READINGS:
        if r["property_id"] == property_id:
            # Handle both datetime objects and ISO strings
            if isinstance(r["timestamp"], str):
                reading_time = datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00"))
            else:
                reading_time = r["timestamp"]
            
            if reading_time > recent_cutoff:
                recent_readings.append(r)
    
    # Get active alerts
    active_alerts = [a for a in MAINTENANCE_ALERTS if a["property_id"] == property_id 
                    and a["status"] == AlertStatus.ACTIVE]
    
    # Calculate health score
    base_score = 95.0
    
    # Deduct points for abnormal readings
    abnormal_readings = [r for r in recent_readings if not r["is_normal"]]
    base_score -= len(abnormal_readings) * 5
    
    # Deduct points for active alerts
    for alert in active_alerts:
        if alert["priority"] == AlertPriority.CRITICAL:
            base_score -= 25
        elif alert["priority"] == AlertPriority.HIGH:
            base_score -= 15
        elif alert["priority"] == AlertPriority.MEDIUM:
            base_score -= 10
        else:
            base_score -= 5
    
    health_score = max(0, min(100, base_score))
    
    # Calculate system status
    system_status = {
        "AC System": "normal",
        "Water": "normal", 
        "Security": "normal",
        "Air Quality": "normal",
        "Power": "normal"
    }
    
    # Update system status based on alerts
    for alert in active_alerts:
        if alert["sensor_type"] in [SensorType.HVAC_TEMPERATURE, SensorType.HVAC_RUNTIME]:
            system_status["AC System"] = "alert" if alert["priority"] in [AlertPriority.HIGH, AlertPriority.CRITICAL] else "warning"
        elif alert["sensor_type"] in [SensorType.WATER_LEAK, SensorType.WATER_PRESSURE]:
            system_status["Water"] = "alert" if alert["priority"] in [AlertPriority.HIGH, AlertPriority.CRITICAL] else "warning"
        elif alert["sensor_type"] == SensorType.AIR_QUALITY:
            system_status["Air Quality"] = "alert" if alert["priority"] in [AlertPriority.HIGH, AlertPriority.CRITICAL] else "warning"
        elif alert["sensor_type"] == SensorType.ENERGY_USAGE:
            system_status["Power"] = "alert" if alert["priority"] in [AlertPriority.HIGH, AlertPriority.CRITICAL] else "warning"
    
    # Calculate energy efficiency (mock calculation)
    energy_readings = [r for r in recent_readings if r["sensor_type"] == SensorType.ENERGY_USAGE]
    avg_energy = sum(r["value"] for r in energy_readings) / max(len(energy_readings), 1)
    energy_efficiency = max(0, min(100, 100 - (avg_energy - 25) * 2))  # Baseline 25 kWh
    
    # Predict future issues
    predicted_issues = []
    if len([r for r in recent_readings if r["sensor_type"] == SensorType.HVAC_RUNTIME and r["value"] > 80]) > 5:
        predicted_issues.append("AC filter replacement due within 2 weeks")
    if len([r for r in recent_readings if r["sensor_type"] == SensorType.HUMIDITY and r["value"] > 75]) > 3:
        predicted_issues.append("Potential ventilation system maintenance needed")
    
    return PropertyHealthStatus(
        property_id=property_id,
        overall_health_score=health_score,
        last_updated=datetime.now(timezone.utc),
        system_status=system_status,
        active_alerts_count=len(active_alerts),
        maintenance_items_due=len([a for a in active_alerts if a.get("maintenance_due_date") and 
                                  isinstance(a["maintenance_due_date"], (str, datetime)) and
                                  (datetime.fromisoformat(a["maintenance_due_date"].replace("Z", "+00:00")) if isinstance(a["maintenance_due_date"], str) 
                                   else a["maintenance_due_date"]) <= datetime.now(timezone.utc) + timedelta(days=7)]),
        energy_efficiency_score=energy_efficiency,
        predicted_issues=predicted_issues
    )

class SmartStayOptimizer:
    def __init__(self, property_data: Dict):
        self.property = property_data
        self.owners = property_data["owners"]
        
    def optimize_schedule(self, year: int) -> OptimizedSchedule:
        """Main optimization algorithm for SmartStay scheduling"""
        
        # Calculate total days each owner should get
        owner_allocations = {}
        for owner in self.owners:
            owner_allocations[owner["id"]] = get_share_days(owner["ownership_share"])
        
        # Generate date range for the year
        start_date = date(year, 1, 1)
        end_date = date(year, 12, 31)
        current_date = start_date
        dates = []
        
        while current_date <= end_date:
            dates.append(current_date)
            current_date += timedelta(days=1)
        
        holidays = get_holiday_dates(year)
        property_type = PropertyType(self.property["property_type"])
        
        # Create preference matrix for all owners and dates
        preference_matrix = {}
        for owner in self.owners:
            preference_matrix[owner["id"]] = {}
            for date_obj in dates:
                score = calculate_preference_score(owner, date_obj, holidays)
                preference_matrix[owner["id"]][date_obj] = score
        
        # Optimization algorithm using weighted allocation
        schedule = []
        owner_used_days = {owner["id"]: 0 for owner in self.owners}
        peak_season_allocation = {owner["id"]: 0 for owner in self.owners}
        
        # Sort dates by peak season priority (peak dates first for fair distribution)
        peak_dates = [d for d in dates if is_peak_season(d, property_type)]
        regular_dates = [d for d in dates if not is_peak_season(d, property_type)]
        
        # Shuffle to add randomness and prevent bias
        random.shuffle(peak_dates)
        random.shuffle(regular_dates)
        
        # Process peak dates first
        for date_obj in peak_dates:
            best_owner = self._select_best_owner_for_date(
                date_obj, preference_matrix, owner_used_days, owner_allocations
            )
            
            if best_owner:
                schedule.append(ScheduleEntry(
                    date=date_obj.isoformat(),
                    owner_id=best_owner,
                    owner_name=next(o["name"] for o in self.owners if o["id"] == best_owner),
                    is_peak_season=True,
                    is_holiday=self._is_holiday_date(date_obj, holidays),
                    is_available_for_swap=False,
                    swap_offered_by=None
                ))
                owner_used_days[best_owner] += 1
                peak_season_allocation[best_owner] += 1
        
        # Process regular dates
        for date_obj in regular_dates:
            best_owner = self._select_best_owner_for_date(
                date_obj, preference_matrix, owner_used_days, owner_allocations
            )
            
            if best_owner:
                schedule.append(ScheduleEntry(
                    date=date_obj.isoformat(),
                    owner_id=best_owner, 
                    owner_name=next(o["name"] for o in self.owners if o["id"] == best_owner),
                    is_peak_season=False,
                    is_holiday=self._is_holiday_date(date_obj, holidays),
                    is_available_for_swap=False,
                    swap_offered_by=None
                ))
                owner_used_days[best_owner] += 1
        
        # Calculate optimization metrics
        conflict_score = self._calculate_conflict_resolution_score(preference_matrix, schedule)
        
        optimization_summary = {
            "total_days_allocated": len(schedule),
            "owner_allocations": owner_used_days,
            "target_allocations": owner_allocations,
            "allocation_efficiency": self._calculate_allocation_efficiency(owner_used_days, owner_allocations)
        }
        
        return OptimizedSchedule(
            property_id=self.property["id"],
            year=year,
            schedule=schedule,
            conflict_resolution_score=conflict_score,
            peak_week_distribution=peak_season_allocation,
            optimization_summary=optimization_summary
        )
    
    def _select_best_owner_for_date(self, date_obj: date, preference_matrix: Dict, 
                                  used_days: Dict, allocations: Dict) -> Optional[str]:
        """Select the best owner for a specific date based on preferences and fairness"""
        
        candidates = []
        for owner_id in preference_matrix:
            if used_days[owner_id] < allocations[owner_id]:  # Owner hasn't used all their days
                preference_score = preference_matrix[owner_id][date_obj]
                
                # Fairness factor - prioritize owners who are behind their allocation
                allocation_ratio = used_days[owner_id] / max(allocations[owner_id], 1)
                fairness_factor = 1 - allocation_ratio  # Higher when owner has used fewer days
                
                # Combined score
                combined_score = preference_score * 0.7 + fairness_factor * 0.3
                
                candidates.append((owner_id, combined_score))
        
        if not candidates:
            return None
        
        # Sort by combined score and return best match
        candidates.sort(key=lambda x: x[1], reverse=True)
        return candidates[0][0]
    
    def _is_holiday_date(self, date_obj: date, holidays: Dict[str, date]) -> bool:
        """Check if date is within holiday period"""
        for holiday_date in holidays.values():
            if abs((date_obj - holiday_date).days) <= 1:
                return True
        return False
    
    def _calculate_conflict_resolution_score(self, preference_matrix: Dict, schedule: List[ScheduleEntry]) -> float:
        """Calculate how well owner preferences were satisfied"""
        total_score = 0
        total_entries = 0
        
        for entry in schedule:
            date_obj = date.fromisoformat(entry.date)
            preference_score = preference_matrix[entry.owner_id][date_obj]
            total_score += preference_score
            total_entries += 1
        
        return total_score / max(total_entries, 1)
    
    def _calculate_allocation_efficiency(self, used_days: Dict, target_days: Dict) -> float:
        """Calculate how close actual allocations are to target allocations"""
        efficiency_scores = []
        
        for owner_id in used_days:
            if target_days[owner_id] > 0:
                efficiency = min(used_days[owner_id] / target_days[owner_id], 1.0)
                efficiency_scores.append(efficiency)
        
        return sum(efficiency_scores) / max(len(efficiency_scores), 1)

# API Routes
@api_router.get("/")
async def root():
    return {"message": "Elite Vacation Homes API - Indian Luxury Properties with Smart Pricing (INR)"}

# Property Management Routes (same as before)
@api_router.get("/properties", response_model=List[Property])
async def get_properties():
    """Get all properties"""
    return [Property(**prop) for prop in SAMPLE_PROPERTIES]

@api_router.get("/properties/{property_id}", response_model=Property)
async def get_property(property_id: str):
    """Get specific property"""
    prop = next((p for p in SAMPLE_PROPERTIES if p["id"] == property_id), None)
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    return Property(**prop)

@api_router.post("/properties", response_model=Property)
async def create_property(property_data: PropertyCreate):
    """Create new property"""
    new_property = Property(**property_data.dict())
    # In real implementation, this would save to database
    SAMPLE_PROPERTIES.append(new_property.dict())
    return new_property

@api_router.put("/properties/{property_id}", response_model=Property)
async def update_property(property_id: str, property_data: PropertyCreate):
    """Update existing property"""
    prop_index = next((i for i, p in enumerate(SAMPLE_PROPERTIES) if p["id"] == property_id), None)
    if prop_index is None:
        raise HTTPException(status_code=404, detail="Property not found")
    
    # Update property while preserving owners and id
    updated_prop = SAMPLE_PROPERTIES[prop_index].copy()
    updated_prop.update(property_data.dict())
    SAMPLE_PROPERTIES[prop_index] = updated_prop
    
    return Property(**updated_prop)

@api_router.delete("/properties/{property_id}")
async def delete_property(property_id: str):
    """Delete property"""
    prop_index = next((i for i, p in enumerate(SAMPLE_PROPERTIES) if p["id"] == property_id), None)
    if prop_index is None:
        raise HTTPException(status_code=404, detail="Property not found")
    
    deleted_prop = SAMPLE_PROPERTIES.pop(prop_index)
    return {"message": f"Property {deleted_prop['name']} deleted successfully"}

# Owner Management Routes
@api_router.post("/properties/{property_id}/owners", response_model=Owner)
async def add_owner_to_property(property_id: str, owner_data: OwnerCreate):
    """Add owner to property"""
    prop_index = next((i for i, p in enumerate(SAMPLE_PROPERTIES) if p["id"] == property_id), None)
    if prop_index is None:
        raise HTTPException(status_code=404, detail="Property not found")
    
    new_owner = Owner(**owner_data.dict())
    SAMPLE_PROPERTIES[prop_index]["owners"].append(new_owner.dict())
    
    return new_owner

@api_router.get("/properties/{property_id}/owners", response_model=List[Owner])
async def get_property_owners(property_id: str):
    """Get all owners of a property"""
    prop = next((p for p in SAMPLE_PROPERTIES if p["id"] == property_id), None)
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    
    return [Owner(**owner) for owner in prop["owners"]]

@api_router.delete("/properties/{property_id}/owners/{owner_id}")
async def remove_owner_from_property(property_id: str, owner_id: str):
    """Remove owner from property"""
    prop_index = next((i for i, p in enumerate(SAMPLE_PROPERTIES) if p["id"] == property_id), None)
    if prop_index is None:
        raise HTTPException(status_code=404, detail="Property not found")
    
    owners = SAMPLE_PROPERTIES[prop_index]["owners"]
    owner_index = next((i for i, o in enumerate(owners) if o["id"] == owner_id), None)
    if owner_index is None:
        raise HTTPException(status_code=404, detail="Owner not found")
    
    removed_owner = owners.pop(owner_index)
    return {"message": f"Owner {removed_owner['name']} removed from property"}

# Schedule Management Routes
@api_router.post("/schedule/optimize", response_model=OptimizedSchedule)
async def optimize_schedule(request: ScheduleRequest):
    """Generate optimized schedule using SmartStay algorithm"""
    
    # Find property
    prop = next((p for p in SAMPLE_PROPERTIES if p["id"] == request.property_id), None)
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    
    # Initialize optimizer and generate schedule
    optimizer = SmartStayOptimizer(prop)
    optimized_schedule = optimizer.optimize_schedule(request.year)
    
    # Apply any active swaps to the schedule
    optimized_schedule = apply_swaps_to_schedule(optimized_schedule)
    
    return optimized_schedule

@api_router.get("/schedule/{property_id}/{year}", response_model=OptimizedSchedule)
async def get_schedule(property_id: str, year: int):
    """Get optimized schedule for property and year"""
    
    # Find property
    prop = next((p for p in SAMPLE_PROPERTIES if p["id"] == property_id), None)
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    
    # Generate schedule
    optimizer = SmartStayOptimizer(prop)
    optimized_schedule = optimizer.optimize_schedule(year)
    
    # Apply any active swaps to the schedule
    optimized_schedule = apply_swaps_to_schedule(optimized_schedule)
    
    return optimized_schedule

# Swap Management Routes
@api_router.post("/properties/{property_id}/swaps/offer", response_model=SwapOffer)
async def offer_days_for_swap(property_id: str, owner_id: str, swap_data: SwapOfferCreate):
    """Owner offers their allocated days for swap"""
    
    # Validate property and owner
    prop = next((p for p in SAMPLE_PROPERTIES if p["id"] == property_id), None)
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    
    owner = next((o for o in prop["owners"] if o["id"] == owner_id), None)
    if not owner:
        raise HTTPException(status_code=404, detail="Owner not found")
    
    # Create swap offer
    swap_offer = SwapOffer(
        property_id=property_id,
        offering_owner_id=owner_id,
        offering_owner_name=owner["name"],
        dates=swap_data.dates,
        reason=swap_data.reason,
        preferences=swap_data.preferences,
        expires_at=datetime.now(timezone.utc) + timedelta(days=30)  # Expires in 30 days
    )
    
    SWAP_OFFERS.append(swap_offer.dict())
    return swap_offer

@api_router.get("/properties/{property_id}/swaps/available", response_model=List[AvailableDay])
async def get_available_days(property_id: str):
    """Get all available days for swap at a property"""
    
    available_days = []
    
    # Find active swap offers for this property
    active_offers = [
        offer for offer in SWAP_OFFERS 
        if offer["property_id"] == property_id and offer["status"] == SwapStatus.PENDING
    ]
    
    # Get property to check peak seasons
    prop = next((p for p in SAMPLE_PROPERTIES if p["id"] == property_id), None)
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    
    property_type = PropertyType(prop["property_type"])
    
    for offer in active_offers:
        for date_str in offer["dates"]:
            date_obj = date.fromisoformat(date_str)
            holidays = get_holiday_dates(date_obj.year)
            
            available_day = AvailableDay(
                date=date_str,
                offering_owner_id=offer["offering_owner_id"],
                offering_owner_name=offer["offering_owner_name"],
                is_peak_season=is_peak_season(date_obj, property_type),
                is_holiday=abs(min((date_obj - holiday_date).days for holiday_date in holidays.values())) <= 1,
                offer_id=offer["id"],
                reason=offer.get("reason")
            )
            available_days.append(available_day)
    
    return available_days

@api_router.post("/swaps/{swap_offer_id}/request", response_model=SwapRequest)
async def request_swap_days(swap_offer_id: str, owner_id: str, request_data: SwapRequestCreate):
    """Owner requests specific days from a swap offer"""
    
    # Find swap offer
    offer = next((o for o in SWAP_OFFERS if o["id"] == swap_offer_id), None)
    if not offer:
        raise HTTPException(status_code=404, detail="Swap offer not found")
    
    if offer["status"] != SwapStatus.PENDING:
        raise HTTPException(status_code=400, detail="Swap offer is no longer available")
    
    # Validate requesting owner
    prop = next((p for p in SAMPLE_PROPERTIES if p["id"] == offer["property_id"]), None)
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    
    owner = next((o for o in prop["owners"] if o["id"] == owner_id), None)
    if not owner:
        raise HTTPException(status_code=404, detail="Owner not found")
    
    if owner_id == offer["offering_owner_id"]:
        raise HTTPException(status_code=400, detail="Cannot request your own offered days")
    
    # Validate requested dates are available
    available_dates = set(offer["dates"])
    requested_dates = set(request_data.requested_dates)
    
    if not requested_dates.issubset(available_dates):
        raise HTTPException(status_code=400, detail="Some requested dates are not available")
    
    # Create swap request
    swap_request = SwapRequest(
        property_id=offer["property_id"],
        requesting_owner_id=owner_id,
        requesting_owner_name=owner["name"],
        swap_offer_id=swap_offer_id,
        requested_dates=request_data.requested_dates,
        message=request_data.message
    )
    
    SWAP_REQUESTS.append(swap_request.dict())
    return swap_request

@api_router.get("/properties/{property_id}/owners/{owner_id}/swap-requests")
async def get_owner_swap_requests(property_id: str, owner_id: str):
    """Get swap requests for an owner (both incoming and outgoing)"""
    
    # Incoming requests (for days the owner offered)
    incoming_requests = []
    owner_offers = [o for o in SWAP_OFFERS if o["offering_owner_id"] == owner_id and o["property_id"] == property_id]
    
    for offer in owner_offers:
        requests_for_offer = [r for r in SWAP_REQUESTS if r["swap_offer_id"] == offer["id"]]
        for request in requests_for_offer:
            incoming_requests.append({
                "type": "incoming",
                "request": request,
                "offer": offer
            })
    
    # Outgoing requests (requests the owner made)
    outgoing_requests = [
        {
            "type": "outgoing", 
            "request": r,
            "offer": next((o for o in SWAP_OFFERS if o["id"] == r["swap_offer_id"]), None)
        }
        for r in SWAP_REQUESTS 
        if r["requesting_owner_id"] == owner_id and r["property_id"] == property_id
    ]
    
    return {
        "incoming_requests": incoming_requests,
        "outgoing_requests": outgoing_requests
    }

@api_router.put("/swap-requests/{request_id}/respond")
async def respond_to_swap_request(request_id: str, owner_id: str, response: SwapApproval):
    """Approve or reject a swap request"""
    
    # Find swap request
    request_index = next((i for i, r in enumerate(SWAP_REQUESTS) if r["id"] == request_id), None)
    if request_index is None:
        raise HTTPException(status_code=404, detail="Swap request not found")
    
    swap_request = SWAP_REQUESTS[request_index]
    
    # Find corresponding offer
    offer_index = next((i for i, o in enumerate(SWAP_OFFERS) if o["id"] == swap_request["swap_offer_id"]), None)
    if offer_index is None:
        raise HTTPException(status_code=404, detail="Swap offer not found")
    
    swap_offer = SWAP_OFFERS[offer_index]
    
    # Validate owner can respond (must be the offering owner)
    if swap_offer["offering_owner_id"] != owner_id:
        raise HTTPException(status_code=403, detail="Only the offering owner can respond to this request")
    
    # Update request status
    if response.approve:
        SWAP_REQUESTS[request_index]["status"] = SwapStatus.APPROVED
        
        # Remove approved dates from the offer
        remaining_dates = [d for d in swap_offer["dates"] if d not in swap_request["requested_dates"]]
        SWAP_OFFERS[offer_index]["dates"] = remaining_dates
        
        # If no dates left in offer, mark it as completed
        if not remaining_dates:
            SWAP_OFFERS[offer_index]["status"] = SwapStatus.APPROVED
            
    else:
        SWAP_REQUESTS[request_index]["status"] = SwapStatus.REJECTED
    
    SWAP_REQUESTS[request_index]["responded_at"] = datetime.now(timezone.utc)
    
    return {
        "message": f"Swap request {'approved' if response.approve else 'rejected'} successfully",
        "request": SWAP_REQUESTS[request_index]
    }

def apply_swaps_to_schedule(schedule: OptimizedSchedule) -> OptimizedSchedule:
    """Apply approved swaps to the schedule"""
    
    # Get approved swap requests for this property
    approved_swaps = [
        r for r in SWAP_REQUESTS 
        if r["property_id"] == schedule.property_id and r["status"] == SwapStatus.APPROVED
    ]
    
    # Update schedule entries for swapped dates
    for swap in approved_swaps:
        for i, entry in enumerate(schedule.schedule):
            if entry.date in swap["requested_dates"]:
                # Find the requesting owner's name
                requesting_owner_name = swap["requesting_owner_name"]
                
                # Update the schedule entry
                schedule.schedule[i] = ScheduleEntry(
                    date=entry.date,
                    owner_id=swap["requesting_owner_id"],
                    owner_name=requesting_owner_name,
                    is_peak_season=entry.is_peak_season,
                    is_holiday=entry.is_holiday,
                    is_available_for_swap=False,
                    swap_offered_by=entry.owner_id  # Track original owner
                )
    
    return schedule

# IoT and Maintenance Routes
@api_router.post("/properties/{property_id}/sensors/readings", response_model=SensorReading)
async def create_sensor_reading(property_id: str, reading_data: SensorReadingCreate):
    """Record new sensor reading"""
    
    # Validate property exists
    prop = next((p for p in SAMPLE_PROPERTIES if p["id"] == property_id), None)
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    
    # Create sensor reading
    reading = SensorReading(**reading_data.dict())
    SENSOR_READINGS.append(reading.dict())
    
    # Analyze reading for potential alerts
    alert = analyze_sensor_reading(reading)
    if alert:
        MAINTENANCE_ALERTS.append(alert.dict())
    
    return reading

@api_router.get("/properties/{property_id}/sensors/readings")
async def get_sensor_readings(property_id: str, hours: int = 24, sensor_type: Optional[SensorType] = None):
    """Get recent sensor readings for a property"""
    
    # Get readings from last N hours
    cutoff_time = datetime.now(timezone.utc) - timedelta(hours=hours)
    
    readings = []
    for reading in SENSOR_READINGS:
        if reading["property_id"] == property_id:
            reading_time = datetime.fromisoformat(reading["timestamp"].replace("Z", "+00:00"))
            if reading_time >= cutoff_time:
                if sensor_type is None or reading["sensor_type"] == sensor_type:
                    readings.append(reading)
    
    return readings

@api_router.post("/properties/{property_id}/sensors/generate-mock-data")
async def generate_mock_sensor_data(property_id: str):
    """Generate mock sensor data for demonstration"""
    
    # Validate property exists
    prop = next((p for p in SAMPLE_PROPERTIES if p["id"] == property_id), None)
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    
    # Define sensor locations based on property type
    locations = {
        PropertyType.OCEANFRONT_VILLA: ["Living Room", "Master Bedroom", "Kitchen", "Pool Area", "Terrace"],
        PropertyType.MOUNTAIN_RETREAT: ["Great Room", "Master Bedroom", "Kitchen", "Spa Area", "Balcony"],
        PropertyType.BACKWATER_RESORT: ["Main Suite", "Dining Area", "Spa Room", "Boat Deck", "Garden"],
        PropertyType.HILL_STATION_COTTAGE: ["Living Room", "Bedroom", "Kitchen", "Study", "Veranda"]
    }
    
    property_type = PropertyType(prop["property_type"])
    sensor_locations = locations.get(property_type, ["Living Room", "Bedroom", "Kitchen"])
    
    # Generate readings for different sensor types
    sensor_types = [
        SensorType.HVAC_TEMPERATURE,
        SensorType.HVAC_RUNTIME,
        SensorType.HUMIDITY,
        SensorType.WATER_PRESSURE,
        SensorType.AIR_QUALITY,
        SensorType.ENERGY_USAGE
    ]
    
    generated_readings = []
    generated_alerts = []
    
    for sensor_type in sensor_types:
        for location in sensor_locations[:3]:  # 3 locations per sensor type
            reading = generate_mock_sensor_reading(property_id, sensor_type, location)
            SENSOR_READINGS.append(reading.dict())
            generated_readings.append(reading)
            
            # Check for alerts
            alert = analyze_sensor_reading(reading)
            if alert:
                MAINTENANCE_ALERTS.append(alert.dict())
                generated_alerts.append(alert)
    
    return {
        "message": f"Generated {len(generated_readings)} sensor readings for Indian property",
        "readings_count": len(generated_readings),
        "alerts_generated": len(generated_alerts),
        "sample_readings": generated_readings[:5]  # Show first 5 for demo
    }

@api_router.get("/properties/{property_id}/maintenance/alerts", response_model=List[MaintenanceAlert])
async def get_maintenance_alerts(property_id: str, status: Optional[AlertStatus] = None):
    """Get maintenance alerts for a property"""
    
    alerts = []
    for alert in MAINTENANCE_ALERTS:
        if alert["property_id"] == property_id:
            if status is None or alert["status"] == status:
                alerts.append(alert)
    
    # Sort by priority and creation time
    priority_order = {AlertPriority.CRITICAL: 0, AlertPriority.HIGH: 1, AlertPriority.MEDIUM: 2, AlertPriority.LOW: 3}
    alerts.sort(key=lambda x: (priority_order.get(x["priority"], 4), x["created_at"]), reverse=True)
    
    return [MaintenanceAlert(**alert) for alert in alerts]

@api_router.put("/maintenance/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str):
    """Acknowledge a maintenance alert"""
    
    alert_index = next((i for i, a in enumerate(MAINTENANCE_ALERTS) if a["id"] == alert_id), None)
    if alert_index is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    MAINTENANCE_ALERTS[alert_index]["status"] = AlertStatus.ACKNOWLEDGED
    MAINTENANCE_ALERTS[alert_index]["acknowledged_at"] = datetime.now(timezone.utc)
    
    return {"message": "Alert acknowledged successfully"}

@api_router.put("/maintenance/alerts/{alert_id}/resolve")
async def resolve_alert(alert_id: str):
    """Mark a maintenance alert as resolved"""
    
    alert_index = next((i for i, a in enumerate(MAINTENANCE_ALERTS) if a["id"] == alert_id), None)
    if alert_index is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    MAINTENANCE_ALERTS[alert_index]["status"] = AlertStatus.RESOLVED
    MAINTENANCE_ALERTS[alert_index]["resolved_at"] = datetime.now(timezone.utc)
    
    return {"message": "Alert resolved successfully"}

@api_router.get("/properties/{property_id}/health", response_model=PropertyHealthStatus)
async def get_property_health(property_id: str):
    """Get overall property health status"""
    
    # Validate property exists
    prop = next((p for p in SAMPLE_PROPERTIES if p["id"] == property_id), None)
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    
    health_status = calculate_property_health_score(property_id)
    return health_status

# Smart Pricing Routes
@api_router.get("/pricing/market-data")
async def get_market_data():
    """Get current market data for all Indian locations"""
    return [MarketData(**md) for md in MARKET_DATA]

@api_router.post("/pricing/calculate", response_model=ShareValuation)
async def calculate_share_price(pricing_request: PricingRequest):
    """Calculate recommended share price using Smart Pricing algorithm"""
    
    pricing_engine = SmartPricingEngine()
    
    try:
        valuation = pricing_engine.calculate_share_valuation(
            pricing_request.property_id,
            pricing_request.ownership_share
        )
        return valuation
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@api_router.get("/pricing/{property_id}/{ownership_share}", response_model=ShareValuation)
async def get_share_valuation(property_id: str, ownership_share: OwnershipShare):
    """Get current share valuation for a property"""
    
    pricing_engine = SmartPricingEngine()
    
    try:
        valuation = pricing_engine.calculate_share_valuation(property_id, ownership_share)
        return valuation
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@api_router.get("/investment/{property_id}/owners/{owner_id}/performance", response_model=InvestmentPerformance)
async def get_investment_performance(property_id: str, owner_id: str):
    """Get investment performance for a specific owner"""
    
    pricing_engine = SmartPricingEngine()
    
    try:
        performance = pricing_engine.calculate_investment_performance(property_id, owner_id)
        return performance
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@api_router.get("/investment/{property_id}/portfolio")
async def get_property_investment_overview(property_id: str):
    """Get investment overview for all owners of a property"""
    
    # Validate property exists
    prop = next((p for p in SAMPLE_PROPERTIES if p["id"] == property_id), None)
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    
    pricing_engine = SmartPricingEngine()
    owner_performances = []
    
    for owner in prop["owners"]:
        try:
            performance = pricing_engine.calculate_investment_performance(property_id, owner["id"])
            owner_performances.append(performance)
        except Exception as e:
            continue
    
    # Calculate portfolio metrics
    total_invested = sum(p.initial_investment for p in owner_performances)
    total_current_value = sum(p.current_value for p in owner_performances)
    avg_roi = sum(p.annual_roi for p in owner_performances) / len(owner_performances) if owner_performances else 0
    
    return {
        "property_id": property_id,
        "property_name": prop["name"],
        "total_property_value": prop.get("market_value", 0),
        "total_invested": total_invested,
        "total_current_value": total_current_value,
        "portfolio_roi": avg_roi,
        "owner_count": len(owner_performances),
        "owner_performances": owner_performances
    }

# Platform Stats Route
@api_router.get("/stats")
async def get_platform_stats():
    """Get platform-wide statistics for Indian luxury vacation homes"""
    total_properties = len(SAMPLE_PROPERTIES)
    total_owners = sum(len(prop["owners"]) for prop in SAMPLE_PROPERTIES)
    property_types = {}
    
    for prop in SAMPLE_PROPERTIES:
        prop_type = prop["property_type"]
        property_types[prop_type] = property_types.get(prop_type, 0) + 1
    
    # Calculate swap stats
    active_offers = len([o for o in SWAP_OFFERS if o["status"] == SwapStatus.PENDING])
    completed_swaps = len([r for r in SWAP_REQUESTS if r["status"] == SwapStatus.APPROVED])
    
    # Calculate IoT stats
    total_sensors = len(set((r["property_id"], r["sensor_type"], r["sensor_location"]) for r in SENSOR_READINGS))
    active_alerts = len([a for a in MAINTENANCE_ALERTS if a["status"] == AlertStatus.ACTIVE])
    critical_alerts = len([a for a in MAINTENANCE_ALERTS if a["status"] == AlertStatus.ACTIVE and a["priority"] == AlertPriority.CRITICAL])
    
    # Calculate investment stats (in INR)
    total_portfolio_value = sum(prop.get("market_value", 0) for prop in SAMPLE_PROPERTIES)
    
    return {
        "total_properties": total_properties,
        "total_owners": total_owners,
        "property_types": property_types,
        "active_schedules": total_properties,
        "active_swap_offers": active_offers,
        "completed_swaps": completed_swaps,
        "total_sensors": total_sensors,
        "active_maintenance_alerts": active_alerts,
        "critical_alerts": critical_alerts,
        "total_portfolio_value": total_portfolio_value,  # In INR
        "currency": "INR",
        "sensor_readings_24h": len([r for r in SENSOR_READINGS 
                                   if isinstance(r.get("timestamp"), str) and datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00")) > datetime.now(timezone.utc) - timedelta(hours=24)])
    }

# Payment Routes - Razorpay Integration
@api_router.post("/payments/create-order", response_model=Dict[str, Any])
async def create_payment_order(request: PaymentOrderRequest):
    """Create a Razorpay payment order for property transactions"""
    try:
        # Convert amount from INR to paise (multiply by 100)
        amount_paise = int(request.amount * 100)
        
        # Check if we're in demo/test mode (using default test keys)
        razorpay_key_id = os.environ.get('RAZORPAY_KEY_ID', 'rzp_test_1234567890123456')
        is_demo_mode = razorpay_key_id == 'rzp_test_1234567890123456'
        
        if is_demo_mode:
            # Demo mode - create mock Razorpay order
            razorpay_order = {
                "id": f"order_demo_{uuid.uuid4().hex[:12]}",
                "amount": amount_paise,
                "currency": "INR",
                "status": "created"
            }
            logger.info(f"Demo mode: Created mock payment order for ₹{request.amount:,.0f}")
        else:
            # Production mode - create actual Razorpay order
            razorpay_order = razorpay_client.order.create({
                "amount": amount_paise,
                "currency": "INR",
                "payment_capture": 1,  # Auto-capture payments
                "notes": {
                    "property_id": request.property_id,
                    "owner_id": request.owner_id,
                    "transaction_type": request.transaction_type.value
                }
            })
        
        # Create payment order record
        payment_order = PaymentOrder(
            razorpay_order_id=razorpay_order["id"],
            property_id=request.property_id,
            owner_id=request.owner_id,
            transaction_type=request.transaction_type,
            amount=amount_paise,
            metadata=request.metadata
        )
        
        # Store in database (in production, this would be MongoDB)
        # For now, we'll use in-memory storage
        if not hasattr(create_payment_order, "orders"):
            create_payment_order.orders = {}
        create_payment_order.orders[payment_order.id] = payment_order.dict()
        
        return {
            "order_id": payment_order.id,
            "razorpay_order_id": razorpay_order["id"],
            "amount": amount_paise,
            "currency": "INR",
            "key": razorpay_key_id,
            "demo_mode": is_demo_mode,
            "metadata": {
                "property_id": request.property_id,
                "owner_id": request.owner_id,
                "transaction_type": request.transaction_type.value,
                "amount_inr": request.amount
            }
        }
        
    except Exception as e:
        logger.error(f"Error creating payment order: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create payment order: {str(e)}")

@api_router.post("/payments/verify")
async def verify_payment(request: Request):
    """Verify payment signature and update order status"""
    try:
        body = await request.json()
        
        # Extract Razorpay response
        razorpay_order_id = body.get("razorpay_order_id")
        razorpay_payment_id = body.get("razorpay_payment_id")
        razorpay_signature = body.get("razorpay_signature")
        
        # Verify signature
        try:
            razorpay_client.utility.verify_payment_signature({
                'razorpay_order_id': razorpay_order_id,
                'razorpay_payment_id': razorpay_payment_id,
                'razorpay_signature': razorpay_signature
            })
            signature_valid = True
        except:
            signature_valid = False
        
        if not signature_valid:
            raise HTTPException(status_code=400, detail="Invalid payment signature")
        
        # Find and update payment order
        orders = getattr(create_payment_order, "orders", {})
        payment_order = None
        for order_id, order_data in orders.items():
            if order_data["razorpay_order_id"] == razorpay_order_id:
                payment_order = order_data
                payment_order["status"] = PaymentStatus.PAID.value
                payment_order["updated_at"] = datetime.now(timezone.utc).isoformat()
                break
        
        if not payment_order:
            raise HTTPException(status_code=404, detail="Payment order not found")
        
        # Create transaction record
        transaction = PaymentTransaction(
            order_id=payment_order["id"],
            razorpay_payment_id=razorpay_payment_id,
            status=PaymentStatus.PAID,
            amount_paid=payment_order["amount"],
            captured_at=datetime.now(timezone.utc)
        )
        
        # Store transaction (in production, this would be MongoDB)
        if not hasattr(verify_payment, "transactions"):
            verify_payment.transactions = {}
        verify_payment.transactions[transaction.id] = transaction.dict()
        
        return {
            "success": True,
            "payment_id": razorpay_payment_id,
            "order_id": payment_order["id"],
            "amount_paid": payment_order["amount"] / 100,  # Convert back to INR
            "status": "paid",
            "message": "Payment verified successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error verifying payment: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Payment verification failed: {str(e)}")

@api_router.post("/payments/webhook")
async def handle_payment_webhook(request: Request):
    """Handle Razorpay webhooks for payment status updates"""
    try:
        # Get the raw body
        body = await request.body()
        signature = request.headers.get('X-Razorpay-Signature', '')
        
        # Verify webhook signature
        webhook_secret = os.environ.get('RAZORPAY_WEBHOOK_SECRET', 'webhook_secret_test_123')
        try:
            razorpay_client.utility.verify_webhook_signature(
                body.decode('utf-8'),
                signature,
                webhook_secret
            )
        except:
            raise HTTPException(status_code=400, detail="Invalid webhook signature")
        
        # Parse webhook payload
        payload = json.loads(body.decode('utf-8'))
        event_type = payload.get('event')
        
        # Store webhook event (in production, this would be MongoDB)
        webhook_event = PaymentWebhookEvent(
            event=event_type,
            payment_id=payload.get('payload', {}).get('payment', {}).get('entity', {}).get('id'),
            order_id=payload.get('payload', {}).get('payment', {}).get('entity', {}).get('order_id'),
            signature=signature,
            payload=payload
        )
        
        if not hasattr(handle_payment_webhook, "events"):
            handle_payment_webhook.events = {}
        handle_payment_webhook.events[webhook_event.id] = webhook_event.dict()
        
        logger.info(f"Processed webhook event: {event_type}")
        return {"status": "processed", "event": event_type}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing webhook: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Webhook processing failed: {str(e)}")

@api_router.get("/payments/orders/{order_id}")
async def get_payment_order(order_id: str):
    """Get payment order details"""
    orders = getattr(create_payment_order, "orders", {})
    
    if order_id not in orders:
        raise HTTPException(status_code=404, detail="Payment order not found")
    
    order = orders[order_id]
    return {
        "order_id": order_id,
        "property_id": order["property_id"],
        "owner_id": order["owner_id"],
        "transaction_type": order["transaction_type"],
        "amount_inr": order["amount"] / 100,
        "status": order["status"],
        "created_at": order["created_at"],
        "updated_at": order["updated_at"]
    }

@api_router.get("/payments/methods")
async def get_payment_methods():
    """Get available payment methods"""
    return {
        "methods": [
            {
                "type": "upi",
                "name": "UPI",
                "description": "Pay using UPI apps like PhonePe, Google Pay, Paytm",
                "icon": "upi"
            },
            {
                "type": "card",
                "name": "Credit/Debit Card",
                "description": "Visa, MasterCard, Rupay cards",
                "icon": "card"
            },
            {
                "type": "netbanking", 
                "name": "Net Banking",
                "description": "All major Indian banks supported",
                "icon": "bank"
            },
            {
                "type": "wallet",
                "name": "Digital Wallets",
                "description": "Paytm, PhonePe, Amazon Pay wallets",
                "icon": "wallet"
            }
        ],
        "supported_banks": [
            "State Bank of India", "HDFC Bank", "ICICI Bank", "Axis Bank",
            "Kotak Mahindra Bank", "Punjab National Bank", "Bank of Baroda",
            "Canara Bank", "Union Bank", "IDFC First Bank"
        ]
    }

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