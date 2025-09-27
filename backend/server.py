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

class Owner(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    ownership_share: OwnershipShare
    season_preferences: Dict[SeasonPreference, PreferenceLevel]
    holiday_preferences: Dict[str, PreferenceLevel]
    special_dates: List[str] = []  # ISO date strings
    
class Property(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    location: str
    description: str
    image_url: str
    owners: List[Owner] = []
    
class ScheduleEntry(BaseModel):
    date: str  # ISO date string
    owner_id: str
    owner_name: str
    is_peak_season: bool = False
    is_holiday: bool = False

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

# Sample data
SAMPLE_PROPERTIES = [
    {
        "id": "prop_1",
        "name": "Villa Serenity",
        "location": "Malibu, California",
        "description": "Stunning oceanfront villa with infinity pool and private beach access",
        "image_url": "https://images.unsplash.com/photo-1512917774080-9991f1c4c750",
        "owners": [
            {
                "id": "owner_1",
                "name": "Sarah Chen",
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
                "id": "owner_2", 
                "name": "Michael Rodriguez",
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
                "id": "owner_3",
                "name": "Jennifer Walsh",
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
                "id": "owner_4",
                "name": "David Kim",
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
                "id": "owner_5",
                "name": "Lisa Thompson",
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
    }
]

def get_share_days(share: OwnershipShare) -> int:
    """Calculate annual days based on ownership share"""
    share_map = {
        "1/8": 45,  # ~6 weeks
        "1/4": 91,  # ~13 weeks  
        "1/3": 122, # ~17 weeks
        "1/2": 183  # ~26 weeks
    }
    return share_map.get(share, 45)

def is_peak_season(date_obj: date) -> bool:
    """Determine if a date is in peak season (summer, holidays, spring break)"""
    month = date_obj.month
    
    # Summer months (June-August)
    if month in [6, 7, 8]:
        return True
    
    # Spring break (March 15-31)
    if month == 3 and date_obj.day >= 15:
        return True
        
    # Holiday periods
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
        peak_dates = [d for d in dates if is_peak_season(d)]
        regular_dates = [d for d in dates if not is_peak_season(d)]
        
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
                    is_holiday=self._is_holiday_date(date_obj, holidays)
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
                    is_holiday=self._is_holiday_date(date_obj, holidays)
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
    return {"message": "Elite Vacation Homes API"}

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
    
    return optimized_schedule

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