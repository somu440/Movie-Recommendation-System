from fastapi import FastAPI, APIRouter, HTTPException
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

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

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
    MOUNTAIN_CABIN = "mountain_cabin"
    CITY_PENTHOUSE = "city_penthouse"
    BEACHFRONT_HOUSE = "beachfront_house"

class SwapStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"

class SwapType(str, Enum):
    OFFER_DAYS = "offer_days"        # Owner offering their days to others
    REQUEST_DAYS = "request_days"    # Owner requesting available days
    DIRECT_SWAP = "direct_swap"      # Two owners directly swapping dates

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

# Initialize sample properties data (same as before but with swap functionality)
SAMPLE_PROPERTIES = [
    {
        "id": "prop_villa_serenity",
        "name": "Villa Serenity",
        "location": "Malibu, California",
        "description": "Stunning oceanfront villa with infinity pool and private beach access. Experience luxury living with panoramic ocean views and world-class amenities.",
        "property_type": "oceanfront_villa",
        "image_url": "https://images.unsplash.com/photo-1512917774080-9991f1c4c750",
        "amenities": ["Infinity Pool", "Private Beach", "Ocean Views", "Wine Cellar", "Home Theater", "Chef's Kitchen"],
        "max_occupancy": 12,
        "owners": [
            {
                "id": "owner_sarah",
                "name": "Sarah Chen",
                "email": "sarah.chen@email.com",
                "ownership_share": "1/8",
                "season_preferences": {
                    "spring": "prefer",
                    "summer": "must_have",
                    "fall": "neutral",
                    "winter": "avoid"
                },
                "holiday_preferences": {
                    "Memorial Day": "must_have",
                    "July 4th": "prefer",
                    "Labor Day": "prefer",
                    "Thanksgiving": "avoid",
                    "Christmas": "neutral"
                },
                "special_dates": ["2024-07-15", "2024-08-20"]
            },
            {
                "id": "owner_michael", 
                "name": "Michael Rodriguez",
                "email": "michael.rodriguez@email.com",
                "ownership_share": "1/8",
                "season_preferences": {
                    "spring": "prefer",
                    "summer": "prefer", 
                    "fall": "must_have",
                    "winter": "neutral"
                },
                "holiday_preferences": {
                    "Memorial Day": "prefer",
                    "July 4th": "neutral",
                    "Labor Day": "must_have",
                    "Thanksgiving": "must_have",
                    "Christmas": "prefer"
                },
                "special_dates": ["2024-09-10", "2024-11-25"]
            },
            {
                "id": "owner_jennifer",
                "name": "Jennifer Walsh",
                "email": "jennifer.walsh@email.com",
                "ownership_share": "1/4",
                "season_preferences": {
                    "spring": "must_have",
                    "summer": "prefer",
                    "fall": "prefer",
                    "winter": "avoid"
                },
                "holiday_preferences": {
                    "Memorial Day": "prefer",
                    "July 4th": "must_have",
                    "Labor Day": "neutral",
                    "Thanksgiving": "avoid",
                    "Christmas": "avoid"
                },
                "special_dates": ["2024-03-15", "2024-06-01"]
            },
            {
                "id": "owner_david",
                "name": "David Kim",
                "email": "david.kim@email.com",
                "ownership_share": "1/4",
                "season_preferences": {
                    "spring": "neutral",
                    "summer": "prefer",
                    "fall": "prefer", 
                    "winter": "must_have"
                },
                "holiday_preferences": {
                    "Memorial Day": "neutral",
                    "July 4th": "neutral",
                    "Labor Day": "prefer",
                    "Thanksgiving": "prefer",
                    "Christmas": "must_have"
                },
                "special_dates": ["2024-12-20", "2024-01-05"]
            },
            {
                "id": "owner_lisa",
                "name": "Lisa Thompson",
                "email": "lisa.thompson@email.com",
                "ownership_share": "1/4",
                "season_preferences": {
                    "spring": "prefer",
                    "summer": "must_have",
                    "fall": "neutral",
                    "winter": "prefer"
                },
                "holiday_preferences": {
                    "Memorial Day": "must_have",
                    "July 4th": "prefer",
                    "Labor Day": "neutral",
                    "Thanksgiving": "prefer",
                    "Christmas": "must_have"
                },
                "special_dates": ["2024-05-25", "2024-07-20"]
            }
        ]
    },
    {
        "id": "prop_alpine_retreat",
        "name": "Alpine Retreat",
        "location": "Aspen, Colorado",
        "description": "Luxury mountain cabin with ski-in/ski-out access and breathtaking alpine views. Perfect for winter sports enthusiasts and summer mountain adventures.",
        "property_type": "mountain_cabin",
        "image_url": "https://images.unsplash.com/photo-1601565005354-4f3a983ea0c1",
        "amenities": ["Ski-in/Ski-out", "Hot Tub", "Fireplace", "Mountain Views", "Game Room", "Heated Garage"],
        "max_occupancy": 10,
        "owners": [
            {
                "id": "owner_james",
                "name": "James Wilson",
                "email": "james.wilson@email.com",
                "ownership_share": "1/4",
                "season_preferences": {
                    "spring": "neutral",
                    "summer": "prefer",
                    "fall": "prefer",
                    "winter": "must_have"
                },
                "holiday_preferences": {
                    "Memorial Day": "prefer",
                    "July 4th": "prefer",
                    "Labor Day": "neutral",
                    "Thanksgiving": "must_have",
                    "Christmas": "must_have"
                },
                "special_dates": ["2024-12-26", "2024-01-02"]
            },
            {
                "id": "owner_emma",
                "name": "Emma Davis",
                "email": "emma.davis@email.com",
                "ownership_share": "1/4",
                "season_preferences": {
                    "spring": "prefer",
                    "summer": "must_have",
                    "fall": "prefer",
                    "winter": "neutral"
                },
                "holiday_preferences": {
                    "Memorial Day": "must_have",
                    "July 4th": "must_have",
                    "Labor Day": "prefer",
                    "Thanksgiving": "neutral",
                    "Christmas": "prefer"
                },
                "special_dates": ["2024-07-04", "2024-08-15"]
            },
            {
                "id": "owner_robert",
                "name": "Robert Martinez",
                "email": "robert.martinez@email.com",
                "ownership_share": "1/4",
                "season_preferences": {
                    "spring": "must_have",
                    "summer": "prefer",
                    "fall": "must_have",
                    "winter": "avoid"
                },
                "holiday_preferences": {
                    "Memorial Day": "neutral",
                    "July 4th": "neutral",
                    "Labor Day": "must_have",
                    "Thanksgiving": "prefer",
                    "Christmas": "avoid"
                },
                "special_dates": ["2024-09-15", "2024-10-01"]
            },
            {
                "id": "owner_sophia",
                "name": "Sophia Lee",
                "email": "sophia.lee@email.com",
                "ownership_share": "1/4",
                "season_preferences": {
                    "spring": "prefer",
                    "summer": "neutral",
                    "fall": "prefer",
                    "winter": "must_have"
                },
                "holiday_preferences": {
                    "Memorial Day": "avoid",
                    "July 4th": "neutral",
                    "Labor Day": "neutral",
                    "Thanksgiving": "must_have",
                    "Christmas": "must_have"
                },
                "special_dates": ["2024-11-28", "2024-12-15"]
            }
        ]
    },
    {
        "id": "prop_skyline_penthouse",
        "name": "Skyline Penthouse",
        "location": "Manhattan, New York",
        "description": "Ultra-luxury penthouse with 360-degree city views and premium amenities. Experience Manhattan living at its finest with world-class dining and entertainment nearby.",
        "property_type": "city_penthouse",
        "image_url": "https://images.unsplash.com/photo-1568115286680-d203e08a8be6",
        "amenities": ["360° City Views", "Private Terrace", "Concierge", "Rooftop Access", "Wine Storage", "Smart Home"],
        "max_occupancy": 8,
        "owners": [
            {
                "id": "owner_alexander",
                "name": "Alexander Thompson",
                "email": "alexander.thompson@email.com",
                "ownership_share": "1/3",
                "season_preferences": {
                    "spring": "must_have",
                    "summer": "prefer",
                    "fall": "must_have",
                    "winter": "neutral"
                },
                "holiday_preferences": {
                    "Memorial Day": "prefer",
                    "July 4th": "must_have",
                    "Labor Day": "prefer",
                    "Thanksgiving": "must_have",
                    "Christmas": "prefer"
                },
                "special_dates": ["2024-04-20", "2024-11-01"]
            },
            {
                "id": "owner_olivia",
                "name": "Olivia Anderson",
                "email": "olivia.anderson@email.com",
                "ownership_share": "1/3",
                "season_preferences": {
                    "spring": "prefer",
                    "summer": "neutral",
                    "fall": "prefer",
                    "winter": "must_have"
                },
                "holiday_preferences": {
                    "Memorial Day": "neutral",
                    "July 4th": "avoid",
                    "Labor Day": "neutral",
                    "Thanksgiving": "prefer",
                    "Christmas": "must_have"
                },
                "special_dates": ["2024-12-31", "2024-01-15"]
            },
            {
                "id": "owner_william",
                "name": "William Garcia",
                "email": "william.garcia@email.com",
                "ownership_share": "1/3",
                "season_preferences": {
                    "spring": "neutral",
                    "summer": "must_have",
                    "fall": "neutral",
                    "winter": "prefer"
                },
                "holiday_preferences": {
                    "Memorial Day": "must_have",
                    "July 4th": "prefer",
                    "Labor Day": "must_have",
                    "Thanksgiving": "neutral",
                    "Christmas": "neutral"
                },
                "special_dates": ["2024-06-15", "2024-08-30"]
            }
        ]
    }
]

# In-memory storage for swaps (in production, this would be in MongoDB)
SWAP_OFFERS = []
SWAP_REQUESTS = []

def get_share_days(share: OwnershipShare) -> int:
    """Calculate annual days based on ownership share"""
    share_map = {
        "1/8": 45,  # ~6 weeks
        "1/4": 91,  # ~13 weeks  
        "1/3": 122, # ~17 weeks
        "1/2": 183  # ~26 weeks
    }
    return share_map.get(share, 45)

def is_peak_season(date_obj: date, property_type: PropertyType) -> bool:
    """Determine if a date is in peak season based on property type"""
    month = date_obj.month
    
    # Different peak seasons based on property type
    if property_type == PropertyType.MOUNTAIN_CABIN:
        # Winter (ski season) and summer (hiking season)
        if month in [12, 1, 2, 6, 7, 8]:
            return True
    elif property_type == PropertyType.OCEANFRONT_VILLA or property_type == PropertyType.BEACHFRONT_HOUSE:
        # Summer months for beach properties
        if month in [6, 7, 8]:
            return True
    elif property_type == PropertyType.CITY_PENTHOUSE:
        # Spring and fall for city properties (good weather, fewer tourists)
        if month in [4, 5, 9, 10]:
            return True
    
    # Spring break (March 15-31) is peak for all properties
    if month == 3 and date_obj.day >= 15:
        return True
        
    # Holiday periods are peak for all properties
    holidays = get_holiday_dates(date_obj.year)
    for holiday_date in holidays.values():
        if isinstance(holiday_date, list):
            for hd in holiday_date:
                if abs((date_obj - hd).days) <= 3:  # 3 days around holiday
                    return True
        else:
            if abs((date_obj - holiday_date).days) <= 3:
                return True
    
    return False

def get_holiday_dates(year: int) -> Dict[str, date]:
    """Get major holiday dates for a given year"""
    return {
        "Memorial Day": date(year, 5, 25),  # Approximate
        "July 4th": date(year, 7, 4),
        "Labor Day": date(year, 9, 2),  # Approximate
        "Thanksgiving": date(year, 11, 28),  # Approximate
        "Christmas": date(year, 12, 25)
    }

def calculate_preference_score(owner: Dict, date_obj: date, holidays: Dict[str, date]) -> float:
    """Calculate preference score for owner on specific date"""
    score = 0.5  # Base neutral score
    
    # Season preference scoring
    month = date_obj.month
    if month in [3, 4, 5]:  # Spring
        season = "spring"
    elif month in [6, 7, 8]:  # Summer
        season = "summer" 
    elif month in [9, 10, 11]:  # Fall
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
    return {"message": "Elite Vacation Homes API - Multiple Properties Platform with Swap System"}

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
    
    # Validate dates belong to owner (in real implementation, check current schedule)
    # For now, assume validation passes
    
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

# Platform Stats Route
@api_router.get("/stats")
async def get_platform_stats():
    """Get platform-wide statistics"""
    total_properties = len(SAMPLE_PROPERTIES)
    total_owners = sum(len(prop["owners"]) for prop in SAMPLE_PROPERTIES)
    property_types = {}
    
    for prop in SAMPLE_PROPERTIES:
        prop_type = prop["property_type"]
        property_types[prop_type] = property_types.get(prop_type, 0) + 1
    
    # Calculate swap stats
    active_offers = len([o for o in SWAP_OFFERS if o["status"] == SwapStatus.PENDING])
    completed_swaps = len([r for r in SWAP_REQUESTS if r["status"] == SwapStatus.APPROVED])
    
    return {
        "total_properties": total_properties,
        "total_owners": total_owners,
        "property_types": property_types,
        "active_schedules": total_properties,
        "active_swap_offers": active_offers,
        "completed_swaps": completed_swaps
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