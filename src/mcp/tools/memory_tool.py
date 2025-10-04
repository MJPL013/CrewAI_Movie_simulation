"""
Persistent Memory Tool using MCP
Stores and retrieves storyboard history
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)


class StoryboardMemory:
    """Persistent storyboard memory storage"""
    
    def __init__(self, storage_dir: str = "mcp_memory"):
        """
        Initialize memory storage
        
        Args:
            storage_dir: Directory for memory files
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        self.index_file = self.storage_dir / "index.json"
        self._load_index()
    
    def _load_index(self):
        """Load memory index from disk"""
        if self.index_file.exists():
            try:
                with open(self.index_file, 'r', encoding='utf-8') as f:
                    self.index = json.load(f)
                logger.info(f"Loaded memory index with {len(self.index.get('storyboards', []))} entries")
            except Exception as e:
                logger.error(f"Error loading index: {e}")
                self.index = self._create_empty_index()
        else:
            self.index = self._create_empty_index()
            self._save_index()
    
    def _create_empty_index(self) -> Dict:
        """Create empty index structure"""
        return {
            "storyboards": [],
            "user_preferences": {},
            "common_feedback": [],
            "metadata": {
                "created_at": datetime.now().isoformat(),
                "version": "1.0"
            }
        }
    
    def _save_index(self):
        """Save memory index to disk"""
        try:
            with open(self.index_file, 'w', encoding='utf-8') as f:
                json.dump(self.index, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving index: {e}")
    
    def store_storyboard(
        self,
        job_id: str,
        creative_brief: str,
        storyboard: Dict,
        feedback: Dict,
        metadata: Optional[Dict] = None
    ) -> bool:
        """
        Store storyboard with metadata
        
        Args:
            job_id: Unique job identifier
            creative_brief: Creative brief text
            storyboard: Storyboard JSON structure
            feedback: Feedback dict with scores
            metadata: Optional additional metadata
        
        Returns:
            True if stored successfully
        """
        try:
            # Extract key information
            creative_score = feedback.get('creative_score', 0)
            technical_score = feedback.get('feasibility_score', 0)
            avg_score = (creative_score + technical_score) / 2 if creative_score and technical_score else 0
            
            # Create index entry
            entry = {
                "job_id": job_id,
                "timestamp": datetime.now().isoformat(),
                "creative_brief_summary": creative_brief[:200] + "..." if len(creative_brief) > 200 else creative_brief,
                "num_shots": len(storyboard.get("storyboard", [])),
                "creative_score": creative_score,
                "technical_score": technical_score,
                "average_score": avg_score,
                "tags": self._extract_tags(creative_brief),
                "metadata": metadata or {}
            }
            
            # Store full data in separate file
            storyboard_file = self.storage_dir / f"{job_id}.json"
            full_data = {
                "job_id": job_id,
                "creative_brief": creative_brief,
                "storyboard": storyboard,
                "feedback": feedback,
                "entry": entry,
                "stored_at": datetime.now().isoformat()
            }
            
            with open(storyboard_file, 'w', encoding='utf-8') as f:
                json.dump(full_data, f, indent=2)
            
            # Update index
            # Remove old entry if exists
            self.index["storyboards"] = [
                e for e in self.index["storyboards"] 
                if e["job_id"] != job_id
            ]
            
            # Add new entry
            self.index["storyboards"].append(entry)
            
            # Sort by timestamp (newest first)
            self.index["storyboards"].sort(
                key=lambda x: x["timestamp"], 
                reverse=True
            )
            
            # Keep only last 100 entries in index
            self.index["storyboards"] = self.index["storyboards"][:100]
            
            self._save_index()
            
            logger.info(f"Stored storyboard {job_id} with score {avg_score:.1f}")
            return True
            
        except Exception as e:
            logger.error(f"Error storing storyboard: {e}")
            return False
    
    def retrieve_similar_storyboards(
        self,
        query: Optional[str] = None,
        tags: Optional[List[str]] = None,
        min_score: float = 7.0,
        limit: int = 5
    ) -> List[Dict]:
        """
        Retrieve similar high-quality storyboards
        
        Args:
            query: Text query for similarity matching
            tags: Filter by tags
            min_score: Minimum average score
            limit: Maximum number of results
        
        Returns:
            List of matching storyboards with full data
        """
        results = []
        
        try:
            for entry in self.index["storyboards"]:
                # Filter by score
                avg_score = entry.get("average_score", 0)
                if avg_score < min_score:
                    continue
                
                # Filter by tags
                if tags:
                    entry_tags = entry.get("tags", [])
                    if not any(tag.lower() in [t.lower() for t in entry_tags] for tag in tags):
                        continue
                
                # Filter by query (simple text matching)
                if query:
                    brief = entry.get("creative_brief_summary", "").lower()
                    if query.lower() not in brief:
                        continue
                
                # Load full data
                job_id = entry["job_id"]
                storyboard_file = self.storage_dir / f"{job_id}.json"
                
                if storyboard_file.exists():
                    with open(storyboard_file, 'r', encoding='utf-8') as f:
                        full_data = json.load(f)
                        results.append(full_data)
                
                if len(results) >= limit:
                    break
            
            logger.info(f"Retrieved {len(results)} similar storyboards")
            return results
            
        except Exception as e:
            logger.error(f"Error retrieving storyboards: {e}")
            return []
    
    def get_storyboard_by_id(self, job_id: str) -> Optional[Dict]:
        """
        Get specific storyboard by job ID
        
        Args:
            job_id: Job identifier
        
        Returns:
            Storyboard data or None
        """
        try:
            storyboard_file = self.storage_dir / f"{job_id}.json"
            
            if storyboard_file.exists():
                with open(storyboard_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting storyboard: {e}")
            return None
    
    def _extract_tags(self, text: str) -> List[str]:
        """
        Extract tags from creative brief text
        
        Args:
            text: Creative brief text
        
        Returns:
            List of extracted tags
        """
        keywords = [
            # Genres
            "noir", "action", "drama", "comedy", "horror", "thriller",
            "sci-fi", "fantasy", "documentary", "romantic",
            
            # Scenes
            "interrogation", "chase", "fight", "dialogue", "montage",
            "establishing", "flashback", "dream sequence",
            
            # Moods
            "tense", "suspenseful", "intimate", "epic", "dark",
            "bright", "mysterious", "emotional",
            
            # Shot types
            "wide shot", "close-up", "tracking", "aerial", "pov",
            "handheld", "steady cam",
            
            # Locations
            "interior", "exterior", "urban", "rural", "warehouse",
            "cafe", "office", "street", "rooftop"
        ]
        
        text_lower = text.lower()
        found_tags = []
        
        for keyword in keywords:
            if keyword in text_lower:
                found_tags.append(keyword)
        
        return found_tags
    
    def get_user_preferences(self, user_id: str) -> Dict:
        """
        Get user's common preferences
        
        Args:
            user_id: User identifier
        
        Returns:
            User preferences dict
        """
        return self.index["user_preferences"].get(user_id, {
            "favorite_styles": [],
            "common_equipment": [],
            "preferred_locations": []
        })
    
    def update_user_preferences(
        self,
        user_id: str,
        preferences: Dict
    ):
        """
        Update user preferences
        
        Args:
            user_id: User identifier
            preferences: Preferences dict
        """
        self.index["user_preferences"][user_id] = preferences
        self._save_index()
    
    def get_statistics(self) -> Dict:
        """
        Get memory statistics
        
        Returns:
            Statistics dict
        """
        storyboards = self.index.get("storyboards", [])
        
        if not storyboards:
            return {
                "total_storyboards": 0,
                "average_score": 0,
                "most_common_tags": []
            }
        
        # Calculate statistics
        total = len(storyboards)
        avg_score = sum(s.get("average_score", 0) for s in storyboards) / total
        
        # Count tags
        tag_counts = {}
        for sb in storyboards:
            for tag in sb.get("tags", []):
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        most_common = sorted(
            tag_counts.items(), 
            key=lambda x: x[1], 
            reverse=True
        )[:10]
        
        return {
            "total_storyboards": total,
            "average_score": round(avg_score, 2),
            "most_common_tags": [{"tag": tag, "count": count} for tag, count in most_common],
            "high_quality_count": len([s for s in storyboards if s.get("average_score", 0) >= 8])
        }