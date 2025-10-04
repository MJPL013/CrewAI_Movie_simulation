"""
Production Database Tool
Provides equipment and location information
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ProductionDatabase:
    """Mock production database for equipment/crew/location data"""
    
    def __init__(self):
        """Initialize production database with mock data"""
        self.equipment_catalog = self._load_equipment_catalog()
        self.location_database = self._load_location_database()
        logger.info("ProductionDatabase initialized")
    
    def _load_equipment_catalog(self) -> Dict:
        """Load equipment catalog with pricing and specs"""
        return {
            "cameras": {
                "ARRI Alexa Mini LF": {
                    "available": True,
                    "daily_rate": 1500,
                    "specs": {
                        "sensor": "Large Format 4.5K",
                        "dynamic_range": "14+ stops",
                        "fps": "Up to 60fps at 4.5K"
                    },
                    "suitable_for": [
                        "Wide shots",
                        "Low light",
                        "High detail",
                        "Cinematic look"
                    ],
                    "notes": "Industry standard for high-end productions"
                },
                "RED Komodo 6K": {
                    "available": True,
                    "daily_rate": 800,
                    "specs": {
                        "sensor": "Super 35mm 6K",
                        "dynamic_range": "16+ stops",
                        "fps": "Up to 120fps at 6K"
                    },
                    "suitable_for": [
                        "Action scenes",
                        "Handheld",
                        "Gimbal work",
                        "Slow motion"
                    ],
                    "notes": "Compact and versatile"
                },
                "Sony FX6": {
                    "available": False,
                    "daily_rate": 500,
                    "specs": {
                        "sensor": "Full Frame 4K",
                        "dynamic_range": "15+ stops",
                        "fps": "Up to 120fps at 4K"
                    },
                    "suitable_for": [
                        "Documentary",
                        "Run & gun",
                        "Low light",
                        "Event coverage"
                    ],
                    "notes": "Currently booked until next week"
                },
                "Canon C300 Mark III": {
                    "available": True,
                    "daily_rate": 600,
                    "specs": {
                        "sensor": "Super 35mm 4K",
                        "dynamic_range": "16+ stops",
                        "fps": "Up to 120fps at 4K"
                    },
                    "suitable_for": [
                        "Documentary",
                        "Corporate",
                        "Interviews",
                        "Multi-cam"
                    ],
                    "notes": "Excellent reliability"
                }
            },
            "lenses": {
                "Zeiss Supreme Primes": {
                    "available": True,
                    "daily_rate": 400,
                    "focal_lengths": ["25mm", "35mm", "50mm", "85mm", "100mm"],
                    "specs": {
                        "max_aperture": "T1.5",
                        "coverage": "Full Frame"
                    },
                    "suitable_for": [
                        "Narrative",
                        "Shallow depth of field",
                        "Low light",
                        "Cinematic look"
                    ]
                },
                "Canon CN-E Primes": {
                    "available": True,
                    "daily_rate": 300,
                    "focal_lengths": ["24mm", "35mm", "50mm", "85mm", "135mm"],
                    "specs": {
                        "max_aperture": "T1.5",
                        "coverage": "Super 35 / Full Frame"
                    },
                    "suitable_for": [
                        "General purpose",
                        "Documentary",
                        "Interviews"
                    ]
                },
                "Sigma Art Zoom": {
                    "available": True,
                    "daily_rate": 150,
                    "focal_lengths": ["18-35mm T2", "50-100mm T2"],
                    "specs": {
                        "max_aperture": "T2.0",
                        "coverage": "Super 35"
                    },
                    "suitable_for": [
                        "Run & gun",
                        "Documentary",
                        "Fast-paced"
                    ]
                }
            },
            "lighting": {
                "ARRI SkyPanel S60": {
                    "available": True,
                    "daily_rate": 200,
                    "specs": {
                        "type": "LED Panel",
                        "color_temp": "2800K - 10000K",
                        "power": "300W"
                    },
                    "suitable_for": [
                        "Soft light",
                        "Interviews",
                        "Color tuning",
                        "Energy efficient"
                    ]
                },
                "ARRI M18 HMI": {
                    "available": True,
                    "daily_rate": 250,
                    "specs": {
                        "type": "HMI",
                        "color_temp": "5600K",
                        "power": "1800W"
                    },
                    "suitable_for": [
                        "Daylight matching",
                        "Hard light",
                        "Long throw",
                        "High output"
                    ]
                },
                "Aputure 600d Pro": {
                    "available": True,
                    "daily_rate": 180,
                    "specs": {
                        "type": "LED Point Source",
                        "color_temp": "5600K",
                        "power": "600W"
                    },
                    "suitable_for": [
                        "Key light",
                        "Sun simulation",
                        "Versatile",
                        "Quiet operation"
                    ]
                },
                "Practical LED Tubes": {
                    "available": True,
                    "daily_rate": 50,
                    "specs": {
                        "type": "RGB LED Tubes",
                        "color_temp": "2500K - 10000K",
                        "power": "60W each"
                    },
                    "suitable_for": [
                        "Background",
                        "Accent lighting",
                        "Color effects",
                        "Creative looks"
                    ]
                }
            },
            "grip": {
                "Dana Dolly": {
                    "available": True,
                    "daily_rate": 150,
                    "specs": {
                        "track_length": "8ft (expandable)",
                        "weight_capacity": "100lbs"
                    },
                    "suitable_for": [
                        "Smooth tracking shots",
                        "Slider moves",
                        "Reveals"
                    ]
                },
                "DJI Ronin 2": {
                    "available": True,
                    "daily_rate": 300,
                    "specs": {
                        "payload": "30lbs",
                        "runtime": "2.5 hours"
                    },
                    "suitable_for": [
                        "Stabilized handheld",
                        "Moving shots",
                        "Complex choreography"
                    ]
                },
                "Chapman PeeWee Dolly": {
                    "available": False,
                    "daily_rate": 400,
                    "specs": {
                        "track": "Curved/straight",
                        "seats": "Operator + Camera"
                    },
                    "suitable_for": [
                        "Complex dolly moves",
                        "Professional productions"
                    ],
                    "notes": "Requires dolly grip"
                }
            }
        }
    
    def _load_location_database(self) -> Dict:
        """Load location database with details and pricing"""
        return {
            "Downtown Warehouse": {
                "type": "Interior",
                "size": "Large (5000 sq ft)",
                "permits_required": True,
                "daily_rate": 2000,
                "features": [
                    "High ceilings (20ft)",
                    "Natural light (skylights)",
                    "Loading dock access",
                    "Power: 3-phase available",
                    "Parking for 10 vehicles"
                ],
                "suitable_for": [
                    "Industrial scenes",
                    "Noir aesthetic",
                    "Action sequences",
                    "Large set builds"
                ],
                "restrictions": [
                    "No pyrotechnics",
                    "Noise curfew 10pm",
                    "Insurance required"
                ],
                "contact": "locations@filmstudio.com"
            },
            "Cafe Moderne": {
                "type": "Interior",
                "size": "Small (800 sq ft)",
                "permits_required": False,
                "daily_rate": 500,
                "features": [
                    "Natural light (large windows)",
                    "WiFi available",
                    "Quiet neighborhood",
                    "Kitchen access",
                    "Street parking"
                ],
                "suitable_for": [
                    "Dialogue scenes",
                    "Intimate moments",
                    "Contemporary settings",
                    "Quick shoots"
                ],
                "restrictions": [
                    "Shoot before 6pm (business hours)",
                    "No major set changes",
                    "Respectful of neighbors"
                ],
                "contact": "owner@cafemoderne.com"
            },
            "Urban Rooftop": {
                "type": "Exterior",
                "size": "Medium (2000 sq ft)",
                "permits_required": True,
                "daily_rate": 1500,
                "features": [
                    "City skyline view",
                    "360° access",
                    "Elevator access",
                    "Power available",
                    "Safety railings"
                ],
                "suitable_for": [
                    "Establishing shots",
                    "Dramatic confrontations",
                    "Night scenes",
                    "Wide angles"
                ],
                "restrictions": [
                    "Safety harnesses required",
                    "Weather dependent",
                    "No stunts without coordinator",
                    "Insurance mandatory"
                ],
                "contact": "rooftop@urbanloc.com"
            },
            "Police Station Set": {
                "type": "Interior (Soundstage)",
                "size": "Medium (3000 sq ft)",
                "permits_required": False,
                "daily_rate": 1200,
                "features": [
                    "Pre-built interrogation room",
                    "Bullpen area",
                    "Holding cells",
                    "Soundproofed",
                    "Full lighting grid",
                    "Climate controlled"
                ],
                "suitable_for": [
                    "Police procedurals",
                    "Interrogation scenes",
                    "Multi-room sequences",
                    "Controlled environment"
                ],
                "restrictions": [
                    "No fire effects",
                    "Restore set to original condition"
                ],
                "contact": "stages@filmstudio.com"
            },
            "Industrial Alley": {
                "type": "Exterior",
                "size": "Large (200ft length)",
                "permits_required": True,
                "daily_rate": 800,
                "features": [
                    "Brick walls",
                    "Fire escapes",
                    "Minimal traffic",
                    "Street lighting available",
                    "Varied textures"
                ],
                "suitable_for": [
                    "Chase scenes",
                    "Noir atmosphere",
                    "Night shoots",
                    "Gritty aesthetic"
                ],
                "restrictions": [
                    "Night shoots require police presence",
                    "Noise restrictions after 11pm",
                    "No vehicle modifications to property"
                ],
                "contact": "permits@citylocation.gov"
            }
        }
    
    def check_equipment_availability(
        self,
        equipment_type: str,
        date: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Check equipment availability and specifications
        
        Args:
            equipment_type: Type of equipment (e.g., "camera", "lighting", "ARRI Alexa")
            date: Date in YYYY-MM-DD format (optional)
        
        Returns:
            Equipment details and availability
        """
        try:
            equipment_type_lower = equipment_type.lower()
            results = {}
            category_found = None
            
            # Search through catalog
            for category, items in self.equipment_catalog.items():
                # Check if querying by category
                if equipment_type_lower in category.lower():
                    results = items
                    category_found = category
                    break
                
                # Check individual items
                for name, specs in items.items():
                    if equipment_type_lower in name.lower():
                        results[name] = specs
                        category_found = category
            
            # Generate recommendations
            recommendations = self._recommend_alternatives(
                equipment_type, 
                category_found
            )
            
            return {
                "query": equipment_type,
                "category": category_found,
                "date_requested": date,
                "results": results,
                "recommendations": recommendations,
                "total_found": len(results)
            }
            
        except Exception as e:
            logger.error(f"Error checking equipment: {e}")
            return {
                "query": equipment_type,
                "error": str(e),
                "results": {}
            }
    
    def _recommend_alternatives(
        self, 
        equipment_type: str,
        category: Optional[str]
    ) -> List[Dict[str, str]]:
        """Recommend alternative equipment"""
        recommendations = []
        
        try:
            equipment_lower = equipment_type.lower()
            
            # Camera recommendations
            if "camera" in equipment_lower or category == "cameras":
                if "high end" in equipment_lower or "cinematic" in equipment_lower:
                    recommendations.append({
                        "name": "ARRI Alexa Mini LF",
                        "reason": "Industry standard for high-end cinematic look"
                    })
                elif "action" in equipment_lower or "gimbal" in equipment_lower:
                    recommendations.append({
                        "name": "RED Komodo 6K",
                        "reason": "Compact and perfect for action/gimbal work"
                    })
                elif "documentary" in equipment_lower or "run and gun" in equipment_lower:
                    recommendations.append({
                        "name": "Canon C300 Mark III",
                        "reason": "Reliable and great for documentary style"
                    })
            
            # Lighting recommendations
            elif "light" in equipment_lower or category == "lighting":
                if "soft" in equipment_lower or "interview" in equipment_lower:
                    recommendations.append({
                        "name": "ARRI SkyPanel S60",
                        "reason": "Perfect soft light for interviews"
                    })
                elif "hard" in equipment_lower or "sun" in equipment_lower:
                    recommendations.append({
                        "name": "ARRI M18 HMI",
                        "reason": "Powerful hard light, daylight balanced"
                    })
            
            # Add general recommendations if none found
            if not recommendations:
                recommendations.append({
                    "name": "Contact production coordinator",
                    "reason": "For specific equipment recommendations"
                })
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
        
        return recommendations
    
    def get_location_info(self, location_name: str) -> Dict[str, Any]:
        """
        Get detailed location information
        
        Args:
            location_name: Name of location
        
        Returns:
            Location details, permits, weather, etc.
        """
        try:
            location_name_lower = location_name.lower()
            
            # Search for location
            for name, info in self.location_database.items():
                if location_name_lower in name.lower():
                    return {
                        "name": name,
                        **info,
                        "weather": self._get_weather_info(name),
                        "nearby_services": self._get_nearby_services(name),
                        "estimated_setup_time": self._estimate_setup_time(info)
                    }
            
            # Location not found
            return {
                "error": f"Location '{location_name}' not found in database",
                "suggestions": self._suggest_similar_locations(location_name)
            }
            
        except Exception as e:
            logger.error(f"Error getting location info: {e}")
            return {"error": str(e)}
    
    def _get_weather_info(self, location_name: str) -> Dict[str, str]:
        """Get weather information (mock)"""
        # In production, call actual weather API
        return {
            "current": "Partly cloudy",
            "temperature": "22°C (72°F)",
            "forecast_3day": "Clear skies expected",
            "sunrise": "6:30 AM",
            "sunset": "7:45 PM",
            "golden_hour": "6:45 PM - 7:45 PM"
        }
    
    def _get_nearby_services(self, location_name: str) -> List[str]:
        """Get nearby services (mock)"""
        return [
            "Equipment rental: 2 miles",
            "Catering services: 1 mile",
            "Grip truck parking: On-site",
            "Restrooms: Available",
            "Hospital: 5 miles"
        ]
    
    def _estimate_setup_time(self, location_info: Dict) -> str:
        """Estimate setup time based on location"""
        size = location_info.get("size", "")
        
        if "Large" in size:
            return "4-6 hours"
        elif "Medium" in size:
            return "2-4 hours"
        else:
            return "1-2 hours"
    
    def _suggest_similar_locations(self, query: str) -> List[str]:
        """Suggest similar locations"""
        query_lower = query.lower()
        suggestions = []
        
        for name in self.location_database.keys():
            if any(word in name.lower() for word in query_lower.split()):
                suggestions.append(name)
        
        return suggestions[:3] if suggestions else list(self.location_database.keys())[:3]
    
    def get_full_catalog(self) -> Dict[str, Any]:
        """Get complete equipment catalog"""
        return self.equipment_catalog
    
    def get_all_locations(self) -> Dict[str, Any]:
        """Get all locations"""
        return self.location_database