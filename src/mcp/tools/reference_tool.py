"""
Reference Material Search Tool
Searches for visual references, film examples, and inspiration
"""

from typing import Dict, List, Optional, Any
from pathlib import Path
import json
import logging

logger = logging.getLogger(__name__)


class ReferenceTool:
    """
    Tool for searching and managing visual references
    
    Features:
    - Search reference database by keywords
    - Filter by visual style
    - Store custom references
    - Link to external sources
    """
    
    def __init__(self, reference_dir: str = "references"):
        """
        Initialize reference tool
        
        Args:
            reference_dir: Directory containing reference materials
        """
        self.reference_dir = Path(reference_dir)
        self.reference_dir.mkdir(exist_ok=True)
        
        # Database of references
        self.db_file = self.reference_dir / "reference_database.json"
        self._load_database()
    
    def _load_database(self):
        """Load reference database"""
        if self.db_file.exists():
            try:
                with open(self.db_file, 'r', encoding='utf-8') as f:
                    self.database = json.load(f)
            except Exception as e:
                logger.error(f"Error loading reference database: {e}")
                self.database = self._create_default_database()
        else:
            self.database = self._create_default_database()
            self._save_database()
    
    def _save_database(self):
        """Save reference database"""
        try:
            with open(self.db_file, 'w', encoding='utf-8') as f:
                json.dump(self.database, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving reference database: {e}")
    
    def _create_default_database(self) -> Dict[str, Any]:
        """Create default reference database"""
        return {
            "films": [
                {
                    "title": "Blade Runner 2049",
                    "director": "Denis Villeneuve",
                    "cinematographer": "Roger Deakins",
                    "year": 2017,
                    "styles": ["noir", "sci-fi", "atmospheric"],
                    "notable_scenes": [
                        "Opening desert sequence",
                        "Wallace Corporation interior",
                        "Rooftop meeting"
                    ],
                    "visual_notes": "High contrast, orange/teal color grading, atmospheric lighting"
                },
                {
                    "title": "The Grand Budapest Hotel",
                    "director": "Wes Anderson",
                    "cinematographer": "Robert Yeoman",
                    "year": 2014,
                    "styles": ["symmetrical", "colorful", "whimsical"],
                    "notable_scenes": [
                        "Lobby scenes",
                        "Chase sequences",
                        "Pastry shop"
                    ],
                    "visual_notes": "Perfectly symmetrical framing, pastel colors, wide shots"
                },
                {
                    "title": "Joker",
                    "director": "Todd Phillips",
                    "cinematographer": "Lawrence Sher",
                    "year": 2019,
                    "styles": ["gritty", "urban", "psychological"],
                    "notable_scenes": [
                        "Subway scene",
                        "Talk show sequence",
                        "Staircase dance"
                    ],
                    "visual_notes": "Handheld camera, desaturated colors, close-ups"
                },
                {
                    "title": "Mad Max: Fury Road",
                    "director": "George Miller",
                    "cinematographer": "John Seale",
                    "year": 2015,
                    "styles": ["action", "high-energy", "desert"],
                    "notable_scenes": [
                        "Chase sequences",
                        "Sandstorm",
                        "War rig battles"
                    ],
                    "visual_notes": "Fast cutting, warm color palette, dynamic camera movement"
                },
                {
                    "title": "Moonlight",
                    "director": "Barry Jenkins",
                    "cinematographer": "James Laxton",
                    "year": 2016,
                    "styles": ["intimate", "dramatic", "emotional"],
                    "notable_scenes": [
                        "Beach scene",
                        "Diner conversation",
                        "Bathing sequence"
                    ],
                    "visual_notes": "Natural lighting, blue tones, close intimate framing"
                }
            ],
            "techniques": [
                {
                    "name": "Dutch Angle",
                    "description": "Tilted camera angle creating unease",
                    "used_in": ["The Third Man", "Battlefield Earth"],
                    "best_for": ["tension", "disorientation", "psychological"]
                },
                {
                    "name": "Long Take",
                    "description": "Extended shot without cuts",
                    "used_in": ["1917", "Birdman", "Children of Men"],
                    "best_for": ["immersion", "tension", "showcasing choreography"]
                },
                {
                    "name": "Rack Focus",
                    "description": "Shift focus from foreground to background",
                    "used_in": ["The Godfather", "Jaws"],
                    "best_for": ["revealing information", "directing attention"]
                },
                {
                    "name": "Silhouette Shot",
                    "description": "Subject backlit creating shadow",
                    "used_in": ["The Searchers", "E.T."],
                    "best_for": ["mystery", "drama", "iconic imagery"]
                },
                {
                    "name": "Overhead Shot",
                    "description": "Camera directly above subject",
                    "used_in": ["Wes Anderson films", "Breaking Bad"],
                    "best_for": ["symmetry", "vulnerability", "god's eye view"]
                }
            ],
            "lighting_styles": [
                {
                    "name": "Chiaroscuro",
                    "description": "High contrast light and shadow",
                    "examples": ["Film noir", "The Godfather", "Sin City"],
                    "mood": "dramatic, mysterious, tense",
                    "setup": "Single key light, no fill, deep shadows"
                },
                {
                    "name": "High Key",
                    "description": "Bright, even lighting with minimal shadows",
                    "examples": ["Romantic comedies", "Sitcoms"],
                    "mood": "cheerful, optimistic, safe",
                    "setup": "Multiple lights, soft fill, minimal shadows"
                },
                {
                    "name": "Low Key",
                    "description": "Mostly dark with selective lighting",
                    "examples": ["Horror films", "Thrillers", "Film noir"],
                    "mood": "suspenseful, ominous, intimate",
                    "setup": "Minimal lighting, strong shadows, darkness dominant"
                },
                {
                    "name": "Natural Light",
                    "description": "Using available light sources",
                    "examples": ["Terrence Malick films", "The Revenant"],
                    "mood": "realistic, authentic, immersive",
                    "setup": "Window light, practical lamps, minimal artificial light"
                },
                {
                    "name": "Colored Lighting",
                    "description": "Using colored gels or LED",
                    "examples": ["Blade Runner", "Drive", "Only God Forgives"],
                    "mood": "stylized, atmospheric, surreal",
                    "setup": "Colored lights, neon practicals, gels on lights"
                }
            ],
            "color_palettes": [
                {
                    "name": "Orange & Teal",
                    "description": "Warm skin tones with cool backgrounds",
                    "examples": ["Transformers", "Mad Max", "Tron"],
                    "mood": "modern, blockbuster, cinematic"
                },
                {
                    "name": "Monochromatic",
                    "description": "Single color dominant",
                    "examples": ["The Matrix (green)", "Traffic (yellow/blue)"],
                    "mood": "stylized, thematic, focused"
                },
                {
                    "name": "Desaturated",
                    "description": "Muted, washed-out colors",
                    "examples": ["Saving Private Ryan", "The Road"],
                    "mood": "gritty, realistic, bleak"
                },
                {
                    "name": "Vibrant",
                    "description": "Highly saturated colors",
                    "examples": ["Speed Racer", "Scott Pilgrim"],
                    "mood": "energetic, fantastical, stylized"
                }
            ]
        }
    
    def search_references(
        self,
        query: str,
        style: Optional[str] = None,
        limit: int = 10
    ) -> Dict[str, Any]:
        """
        Search reference database
        
        Args:
            query: Search query
            style: Optional style filter
            limit: Maximum results
            
        Returns:
            Dict with search results
        """
        try:
            results = {
                "films": [],
                "techniques": [],
                "lighting_styles": [],
                "color_palettes": []
            }
            
            query_lower = query.lower()
            
            # Search films
            for film in self.database.get("films", []):
                if self._matches_film(film, query_lower, style):
                    results["films"].append(film)
                    if len(results["films"]) >= limit:
                        break
            
            # Search techniques
            for technique in self.database.get("techniques", []):
                if self._matches_technique(technique, query_lower, style):
                    results["techniques"].append(technique)
            
            # Search lighting styles
            for lighting in self.database.get("lighting_styles", []):
                if self._matches_lighting(lighting, query_lower, style):
                    results["lighting_styles"].append(lighting)
            
            # Search color palettes
            for palette in self.database.get("color_palettes", []):
                if self._matches_palette(palette, query_lower):
                    results["color_palettes"].append(palette)
            
            return {
                "success": True,
                "query": query,
                "style_filter": style,
                "results": results,
                "total_found": sum(len(v) for v in results.values())
            }
            
        except Exception as e:
            logger.error(f"Error searching references: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _matches_film(self, film: Dict, query: str, style: Optional[str]) -> bool:
        """Check if film matches search criteria"""
        # Check style filter
        if style and style.lower() not in [s.lower() for s in film.get("styles", [])]:
            return False
        
        # Check query match
        searchable = " ".join([
            film.get("title", ""),
            film.get("director", ""),
            film.get("visual_notes", ""),
            " ".join(film.get("styles", [])),
            " ".join(film.get("notable_scenes", []))
        ]).lower()
        
        return query in searchable
    
    def _matches_technique(self, technique: Dict, query: str, style: Optional[str]) -> bool:
        """Check if technique matches search criteria"""
        if style and style.lower() not in [s.lower() for s in technique.get("best_for", [])]:
            return False
        
        searchable = " ".join([
            technique.get("name", ""),
            technique.get("description", ""),
            " ".join(technique.get("best_for", []))
        ]).lower()
        
        return query in searchable
    
    def _matches_lighting(self, lighting: Dict, query: str, style: Optional[str]) -> bool:
        """Check if lighting style matches"""
        searchable = " ".join([
            lighting.get("name", ""),
            lighting.get("description", ""),
            lighting.get("mood", ""),
            " ".join(lighting.get("examples", []))
        ]).lower()
        
        return query in searchable
    
    def _matches_palette(self, palette: Dict, query: str) -> bool:
        """Check if color palette matches"""
        searchable = " ".join([
            palette.get("name", ""),
            palette.get("description", ""),
            palette.get("mood", ""),
            " ".join(palette.get("examples", []))
        ]).lower()
        
        return query in searchable
    
    def get_film_reference(self, film_title: str) -> Optional[Dict[str, Any]]:
        """Get specific film reference"""
        for film in self.database.get("films", []):
            if film.get("title", "").lower() == film_title.lower():
                return film
        return None
    
    def get_technique_info(self, technique_name: str) -> Optional[Dict[str, Any]]:
        """Get specific cinematography technique info"""
        for technique in self.database.get("techniques", []):
            if technique.get("name", "").lower() == technique_name.lower():
                return technique
        return None
    
    def get_lighting_style(self, style_name: str) -> Optional[Dict[str, Any]]:
        """Get specific lighting style info"""
        for style in self.database.get("lighting_styles", []):
            if style.get("name", "").lower() == style_name.lower():
                return style
        return None
    
    def add_custom_reference(
        self,
        reference_type: str,
        reference_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Add custom reference to database
        
        Args:
            reference_type: Type ('film', 'technique', 'lighting', 'palette')
            reference_data: Reference data dict
            
        Returns:
            Success status
        """
        try:
            type_map = {
                "film": "films",
                "technique": "techniques",
                "lighting": "lighting_styles",
                "palette": "color_palettes"
            }
            
            if reference_type not in type_map:
                return {
                    "success": False,
                    "error": f"Unknown reference type: {reference_type}"
                }
            
            db_key = type_map[reference_type]
            
            # Add to database
            if db_key not in self.database:
                self.database[db_key] = []
            
            self.database[db_key].append(reference_data)
            
            # Save database
            self._save_database()
            
            return {
                "success": True,
                "message": f"Added {reference_type} reference",
                "reference": reference_data
            }
            
        except Exception as e:
            logger.error(f"Error adding reference: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_style_recommendations(self, scene_description: str) -> Dict[str, Any]:
        """
        Get style recommendations based on scene description
        
        Args:
            scene_description: Description of the scene
            
        Returns:
            Dict with recommendations
        """
        try:
            recommendations = {
                "films": [],
                "techniques": [],
                "lighting": [],
                "color_palettes": []
            }
            
            desc_lower = scene_description.lower()
            
            # Detect keywords
            keywords = {
                "noir": ["noir", "detective", "dark", "mysterious"],
                "action": ["action", "chase", "fight", "fast"],
                "intimate": ["intimate", "dialogue", "conversation", "close"],
                "dramatic": ["dramatic", "tense", "emotional", "intense"],
                "horror": ["horror", "scary", "creepy", "suspense"]
            }
            
            detected_styles = []
            for style, words in keywords.items():
                if any(word in desc_lower for word in words):
                    detected_styles.append(style)
            
            # Get recommendations for each detected style
            for style in detected_styles:
                search_results = self.search_references(style, style=style, limit=3)
                
                if search_results.get("success"):
                    results = search_results.get("results", {})
                    recommendations["films"].extend(results.get("films", [])[:2])
                    recommendations["techniques"].extend(results.get("techniques", [])[:2])
                    recommendations["lighting"].extend(results.get("lighting_styles", [])[:1])
                    recommendations["color_palettes"].extend(results.get("color_palettes", [])[:1])
            
            # Remove duplicates
            recommendations["films"] = self._deduplicate_list(recommendations["films"], "title")
            recommendations["techniques"] = self._deduplicate_list(recommendations["techniques"], "name")
            recommendations["lighting"] = self._deduplicate_list(recommendations["lighting"], "name")
            recommendations["color_palettes"] = self._deduplicate_list(recommendations["color_palettes"], "name")
            
            return {
                "success": True,
                "scene_description": scene_description,
                "detected_styles": detected_styles,
                "recommendations": recommendations
            }
            
        except Exception as e:
            logger.error(f"Error getting recommendations: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _deduplicate_list(self, items: List[Dict], key: str) -> List[Dict]:
        """Remove duplicates from list based on key"""
        seen = set()
        result = []
        for item in items:
            value = item.get(key)
            if value and value not in seen:
                seen.add(value)
                result.append(item)
        return result
    
    def export_references(self, output_file: str) -> Dict[str, Any]:
        """
        Export references to file
        
        Args:
            output_file: Output file path
            
        Returns:
            Success status
        """
        try:
            output_path = Path(output_file)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(self.database, f, indent=2)
            
            return {
                "success": True,
                "message": f"References exported to {output_file}",
                "total_items": sum(len(v) for v in self.database.values())
            }
            
        except Exception as e:
            logger.error(f"Error exporting references: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get reference database statistics"""
        return {
            "total_films": len(self.database.get("films", [])),
            "total_techniques": len(self.database.get("techniques", [])),
            "total_lighting_styles": len(self.database.get("lighting_styles", [])),
            "total_color_palettes": len(self.database.get("color_palettes", [])),
            "database_file": str(self.db_file),
            "all_styles": list(set(
                style
                for film in self.database.get("films", [])
                for style in film.get("styles", [])
            ))
        }