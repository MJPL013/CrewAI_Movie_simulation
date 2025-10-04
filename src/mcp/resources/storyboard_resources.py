"""
MCP Resources for Storyboard Access
Provides URI-based access to storyboard data
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional, List
import logging

logger = logging.getLogger(__name__)


class StoryboardResourceManager:
    """
    Manages storyboard resources accessible via MCP URIs
    
    URI Patterns:
    - storyboard://history/{job_id} - Get specific storyboard
    - storyboard://history/recent - Get recent storyboards
    - storyboard://history/tags/{tag} - Get by tag
    - storyboard://history/score/{min_score} - Get by score
    """
    
    def __init__(self, storage_dir: str = "mcp_memory"):
        """
        Initialize resource manager
        
        Args:
            storage_dir: Directory containing storyboard data
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        self.index_file = self.storage_dir / "index.json"
    
    def get_resource_by_uri(self, uri: str) -> str:
        """
        Get resource by URI
        
        Args:
            uri: Resource URI
            
        Returns:
            Resource content as JSON string
        """
        try:
            # Parse URI
            if not uri.startswith("storyboard://"):
                return json.dumps({"error": "Invalid URI scheme"})
            
            path = uri.replace("storyboard://", "")
            parts = path.split("/")
            
            if len(parts) < 1:
                return json.dumps({"error": "Invalid URI path"})
            
            category = parts[0]
            
            if category == "history":
                return self._get_history_resource(parts[1:])
            
            else:
                return json.dumps({"error": f"Unknown resource category: {category}"})
                
        except Exception as e:
            logger.error(f"Error getting resource {uri}: {e}")
            return json.dumps({"error": str(e)})
    
    def _get_history_resource(self, path_parts: List[str]) -> str:
        """Get history resource"""
        if not path_parts:
            return json.dumps({"error": "History resource requires identifier"})
        
        identifier = path_parts[0]
        
        # Get specific storyboard by job_id
        if len(path_parts) == 1 and identifier not in ["recent", "tags", "score"]:
            return self._get_storyboard_by_id(identifier)
        
        # Get recent storyboards
        elif identifier == "recent":
            limit = int(path_parts[1]) if len(path_parts) > 1 else 10
            return self._get_recent_storyboards(limit)
        
        # Get by tag
        elif identifier == "tags":
            tag = path_parts[1] if len(path_parts) > 1 else None
            if not tag:
                return json.dumps({"error": "Tag parameter required"})
            return self._get_storyboards_by_tag(tag)
        
        # Get by score
        elif identifier == "score":
            min_score = float(path_parts[1]) if len(path_parts) > 1 else 7.0
            return self._get_storyboards_by_score(min_score)
        
        else:
            return json.dumps({"error": f"Unknown history identifier: {identifier}"})
    
    def _get_storyboard_by_id(self, job_id: str) -> str:
        """Get specific storyboard"""
        storyboard_file = self.storage_dir / f"{job_id}.json"
        
        if not storyboard_file.exists():
            return json.dumps({
                "error": f"Storyboard not found: {job_id}",
                "available": False
            })
        
        try:
            with open(storyboard_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return json.dumps(data, indent=2)
        except Exception as e:
            return json.dumps({"error": f"Error reading storyboard: {str(e)}"})
    
    def _get_recent_storyboards(self, limit: int = 10) -> str:
        """Get recent storyboards"""
        if not self.index_file.exists():
            return json.dumps({"storyboards": [], "count": 0})
        
        try:
            with open(self.index_file, 'r', encoding='utf-8') as f:
                index = json.load(f)
            
            storyboards = index.get('storyboards', [])
            
            # Sort by timestamp (newest first)
            storyboards.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
            
            # Limit results
            recent = storyboards[:limit]
            
            return json.dumps({
                "storyboards": recent,
                "count": len(recent),
                "total_available": len(storyboards)
            }, indent=2)
            
        except Exception as e:
            return json.dumps({"error": f"Error reading index: {str(e)}"})
    
    def _get_storyboards_by_tag(self, tag: str) -> str:
        """Get storyboards by tag"""
        if not self.index_file.exists():
            return json.dumps({"storyboards": [], "count": 0})
        
        try:
            with open(self.index_file, 'r', encoding='utf-8') as f:
                index = json.load(f)
            
            storyboards = index.get('storyboards', [])
            
            # Filter by tag
            filtered = [
                sb for sb in storyboards
                if tag.lower() in [t.lower() for t in sb.get('tags', [])]
            ]
            
            return json.dumps({
                "tag": tag,
                "storyboards": filtered,
                "count": len(filtered)
            }, indent=2)
            
        except Exception as e:
            return json.dumps({"error": f"Error filtering by tag: {str(e)}"})
    
    def _get_storyboards_by_score(self, min_score: float) -> str:
        """Get storyboards by minimum score"""
        if not self.index_file.exists():
            return json.dumps({"storyboards": [], "count": 0})
        
        try:
            with open(self.index_file, 'r', encoding='utf-8') as f:
                index = json.load(f)
            
            storyboards = index.get('storyboards', [])
            
            # Filter by score
            filtered = [
                sb for sb in storyboards
                if sb.get('average_score', 0) >= min_score
            ]
            
            # Sort by score (highest first)
            filtered.sort(key=lambda x: x.get('average_score', 0), reverse=True)
            
            return json.dumps({
                "min_score": min_score,
                "storyboards": filtered,
                "count": len(filtered)
            }, indent=2)
            
        except Exception as e:
            return json.dumps({"error": f"Error filtering by score: {str(e)}"})
    
    def list_available_resources(self) -> Dict[str, Any]:
        """
        List all available resources
        
        Returns:
            Dict of available resource URIs and descriptions
        """
        resources = {
            "storyboard://history/{job_id}": {
                "description": "Get specific storyboard by job ID",
                "example": "storyboard://history/abc-123-def-456"
            },
            "storyboard://history/recent": {
                "description": "Get recent storyboards (default: 10)",
                "example": "storyboard://history/recent/20"
            },
            "storyboard://history/tags/{tag}": {
                "description": "Get storyboards by tag",
                "example": "storyboard://history/tags/noir"
            },
            "storyboard://history/score/{min_score}": {
                "description": "Get storyboards with minimum score",
                "example": "storyboard://history/score/8.0"
            }
        }
        
        # Add count of available storyboards
        try:
            if self.index_file.exists():
                with open(self.index_file, 'r', encoding='utf-8') as f:
                    index = json.load(f)
                    total = len(index.get('storyboards', []))
                    resources["_metadata"] = {
                        "total_storyboards": total,
                        "storage_dir": str(self.storage_dir)
                    }
        except Exception as e:
            logger.error(f"Error reading metadata: {e}")
        
        return resources


class EquipmentResourceManager:
    """
    Manages equipment catalog resources
    
    URI Patterns:
    - equipment://catalog - Full equipment catalog
    - equipment://category/{category} - Equipment by category
    - equipment://available - Only available equipment
    """
    
    def __init__(self):
        """Initialize equipment resource manager"""
        from ..tools.production_tool import ProductionDatabase
        self.db = ProductionDatabase()
    
    def get_resource_by_uri(self, uri: str) -> str:
        """Get equipment resource by URI"""
        try:
            if not uri.startswith("equipment://"):
                return json.dumps({"error": "Invalid URI scheme"})
            
            path = uri.replace("equipment://", "")
            parts = path.split("/")
            
            if not parts or parts[0] == "catalog":
                # Full catalog
                return json.dumps(self.db.equipment_catalog, indent=2)
            
            elif parts[0] == "category" and len(parts) > 1:
                # Specific category
                category = parts[1]
                if category in self.db.equipment_catalog:
                    return json.dumps({
                        category: self.db.equipment_catalog[category]
                    }, indent=2)
                else:
                    return json.dumps({"error": f"Category not found: {category}"})
            
            elif parts[0] == "available":
                # Only available equipment
                available = {}
                for category, items in self.db.equipment_catalog.items():
                    available[category] = {
                        name: specs
                        for name, specs in items.items()
                        if specs.get('available', False)
                    }
                return json.dumps(available, indent=2)
            
            else:
                return json.dumps({"error": f"Unknown equipment resource: {parts[0]}"})
                
        except Exception as e:
            logger.error(f"Error getting equipment resource {uri}: {e}")
            return json.dumps({"error": str(e)})
    
    def list_available_resources(self) -> Dict[str, Any]:
        """List available equipment resources"""
        return {
            "equipment://catalog": {
                "description": "Complete equipment catalog",
                "example": "equipment://catalog"
            },
            "equipment://category/{category}": {
                "description": "Equipment by category",
                "example": "equipment://category/cameras",
                "available_categories": list(self.db.equipment_catalog.keys())
            },
            "equipment://available": {
                "description": "Only currently available equipment",
                "example": "equipment://available"
            }
        }


class LocationResourceManager:
    """
    Manages location database resources
    
    URI Patterns:
    - location://database - Full location database
    - location://type/{type} - Locations by type
    - location://search/{query} - Search locations
    """
    
    def __init__(self):
        """Initialize location resource manager"""
        from ..tools.production_tool import ProductionDatabase
        self.db = ProductionDatabase()
    
    def get_resource_by_uri(self, uri: str) -> str:
        """Get location resource by URI"""
        try:
            if not uri.startswith("location://"):
                return json.dumps({"error": "Invalid URI scheme"})
            
            path = uri.replace("location://", "")
            parts = path.split("/")
            
            if not parts or parts[0] == "database":
                # Full database
                return json.dumps(self.db.location_database, indent=2)
            
            elif parts[0] == "type" and len(parts) > 1:
                # Filter by type
                location_type = parts[1]
                filtered = {
                    name: info
                    for name, info in self.db.location_database.items()
                    if info.get('type', '').lower() == location_type.lower()
                }
                return json.dumps(filtered, indent=2)
            
            elif parts[0] == "search" and len(parts) > 1:
                # Search by query
                query = parts[1].lower()
                results = {}
                for name, info in self.db.location_database.items():
                    # Search in name, features, suitable_for
                    if (query in name.lower() or
                        any(query in f.lower() for f in info.get('features', [])) or
                        any(query in s.lower() for s in info.get('suitable_for', []))):
                        results[name] = info
                return json.dumps(results, indent=2)
            
            else:
                return json.dumps({"error": f"Unknown location resource: {parts[0]}"})
                
        except Exception as e:
            logger.error(f"Error getting location resource {uri}: {e}")
            return json.dumps({"error": str(e)})
    
    def list_available_resources(self) -> Dict[str, Any]:
        """List available location resources"""
        return {
            "location://database": {
                "description": "Complete location database",
                "example": "location://database"
            },
            "location://type/{type}": {
                "description": "Locations by type",
                "example": "location://type/Interior"
            },
            "location://search/{query}": {
                "description": "Search locations by keyword",
                "example": "location://search/warehouse"
            }
        }


# Main resource router
class ResourceRouter:
    """Routes URI requests to appropriate resource manager"""
    
    def __init__(self, storage_dir: str = "mcp_memory"):
        """Initialize resource router"""
        self.storyboard_manager = StoryboardResourceManager(storage_dir)
        self.equipment_manager = EquipmentResourceManager()
        self.location_manager = LocationResourceManager()
    
    def get_resource(self, uri: str) -> str:
        """
        Route URI to appropriate resource manager
        
        Args:
            uri: Resource URI
            
        Returns:
            Resource content as JSON string
        """
        if uri.startswith("storyboard://"):
            return self.storyboard_manager.get_resource_by_uri(uri)
        
        elif uri.startswith("equipment://"):
            return self.equipment_manager.get_resource_by_uri(uri)
        
        elif uri.startswith("location://"):
            return self.location_manager.get_resource_by_uri(uri)
        
        else:
            return json.dumps({
                "error": "Unknown URI scheme",
                "supported_schemes": ["storyboard://", "equipment://", "location://"]
            })
    
    def list_all_resources(self) -> Dict[str, Any]:
        """List all available resources"""
        return {
            "storyboard_resources": self.storyboard_manager.list_available_resources(),
            "equipment_resources": self.equipment_manager.list_available_resources(),
            "location_resources": self.location_manager.list_available_resources()
        }