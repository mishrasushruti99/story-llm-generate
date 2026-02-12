# state_manager.py
import json
import os
from datetime import datetime
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, asdict, field

@dataclass
class Protagonist:
    """Character data structure"""
    name: str = ""
    traits: List[str] = field(default_factory=list)
    inventory: List[str] = field(default_factory=list)
    relationships: Dict[str, int] = field(default_factory=dict)  # name: trust_level (-100 to 100)
    stats: Dict[str, int] = field(default_factory=dict)  # e.g., courage: 50, intelligence: 70
    
    def add_trait(self, trait: str):
        """Add a character trait"""
        if trait not in self.traits:
            self.traits.append(trait)
    
    def add_item(self, item: str):
        """Add item to inventory"""
        self.inventory.append(item)
    
    def remove_item(self, item: str) -> bool:
        """Remove item from inventory, return True if successful"""
        if item in self.inventory:
            self.inventory.remove(item)
            return True
        return False
    
    def update_relationship(self, character: str, change: int):
        """Update relationship with another character"""
        current = self.relationships.get(character, 0)
        self.relationships[character] = max(-100, min(100, current + change))
    
    def update_stat(self, stat: str, change: int):
        """Update a character stat"""
        current = self.stats.get(stat, 50)  # Default to 50
        self.stats[stat] = max(0, min(100, current + change))


@dataclass
class StoryChoice:
    """Record of a choice made in the story"""
    chapter: int
    choice_text: str
    outcome: str
    timestamp: str
    consequences: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class StoryFact:
    """Important story event or revelation"""
    chapter: int
    fact: str
    category: str  # e.g., "plot", "character", "world", "secret"
    timestamp: str
    
    def to_dict(self) -> Dict:
        return asdict(self)


class StoryState:
    """Main state manager for the story"""
    
    def __init__(self):
        self.protagonist = Protagonist()
        self.story_facts: List[StoryFact] = []
        self.choice_history: List[StoryChoice] = []
        self.current_chapter: int = 1
        self.genre: str = ""
        self.tone: str = ""
        self.story_title: str = ""
        self.created_at: str = datetime.now().isoformat()
        self.last_saved: Optional[str] = None
        self.total_playtime_seconds: int = 0
        
        # Meta information
        self.metadata: Dict[str, Any] = {
            "version": "1.0",
            "choices_made": 0,
            "endings_reached": 0
        }
    
    def record_choice(self, choice_text: str, outcome: str, consequences: List[str] = None):
        """Record a choice made by the player"""
        choice = StoryChoice(
            chapter=self.current_chapter,
            choice_text=choice_text,
            outcome=outcome,
            timestamp=datetime.now().isoformat(),
            consequences=consequences or []
        )
        self.choice_history.append(choice)
        self.metadata["choices_made"] += 1
    
    def add_fact(self, fact: str, category: str = "plot"):
        """Add an important story fact"""
        story_fact = StoryFact(
            chapter=self.current_chapter,
            fact=fact,
            category=category,
            timestamp=datetime.now().isoformat()
        )
        self.story_facts.append(story_fact)
    
    def get_recent_facts(self, count: int = 5) -> List[StoryFact]:
        """Get the most recent story facts"""
        return self.story_facts[-count:] if self.story_facts else []
    
    def get_facts_by_category(self, category: str) -> List[StoryFact]:
        """Get all facts of a specific category"""
        return [f for f in self.story_facts if f.category == category]
    
    def get_context_summary(self) -> str:
        """Generate a summary of current story context for LLM"""
        summary_parts = [
            f"Chapter: {self.current_chapter}",
            f"Protagonist: {self.protagonist.name}",
            f"Traits: {', '.join(self.protagonist.traits)}",
            f"Inventory: {', '.join(self.protagonist.inventory) if self.protagonist.inventory else 'empty'}",
        ]
        
        # Add recent facts
        recent_facts = self.get_recent_facts(3)
        if recent_facts:
            summary_parts.append("Recent events:")
            for fact in recent_facts:
                summary_parts.append(f"  - {fact.fact}")
        
        # Add relationships
        if self.protagonist.relationships:
            summary_parts.append("Relationships:")
            for char, trust in self.protagonist.relationships.items():
                summary_parts.append(f"  - {char}: {trust}")
        
        return "\n".join(summary_parts)
    
    def save(self, filepath: str):
        """Save story state to JSON file"""
        # Ensure directory exists
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else ".", exist_ok=True)
        
        self.last_saved = datetime.now().isoformat()
        
        save_data = {
            "protagonist": asdict(self.protagonist),
            "story_facts": [f.to_dict() for f in self.story_facts],
            "choice_history": [c.to_dict() for c in self.choice_history],
            "current_chapter": self.current_chapter,
            "genre": self.genre,
            "tone": self.tone,
            "story_title": self.story_title,
            "created_at": self.created_at,
            "last_saved": self.last_saved,
            "total_playtime_seconds": self.total_playtime_seconds,
            "metadata": self.metadata
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(save_data, f, indent=2, ensure_ascii=False)
    
    @classmethod
    def load(cls, filepath: str) -> 'StoryState':
        """Load story state from JSON file"""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Save file not found: {filepath}")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        state = cls()
        
        # Load protagonist
        state.protagonist = Protagonist(**data['protagonist'])
        
        # Load story facts
        state.story_facts = [StoryFact(**f) for f in data['story_facts']]
        
        # Load choice history
        state.choice_history = [StoryChoice(**c) for c in data['choice_history']]
        
        # Load other fields
        state.current_chapter = data['current_chapter']
        state.genre = data.get('genre', '')
        state.tone = data.get('tone', '')
        state.story_title = data.get('story_title', '')
        state.created_at = data.get('created_at', datetime.now().isoformat())
        state.last_saved = data.get('last_saved')
        state.total_playtime_seconds = data.get('total_playtime_seconds', 0)
        state.metadata = data.get('metadata', {})
        
        return state
    
    def list_saves(saves_directory: str = "saves") -> List[Dict[str, str]]:
        """List all available save files"""
        if not os.path.exists(saves_directory):
            return []
        
        saves = []
        for filename in os.listdir(saves_directory):
            if filename.endswith('.json'):
                filepath = os.path.join(saves_directory, filename)
                try:
                    with open(filepath, 'r') as f:
                        data = json.load(f)
                    
                    saves.append({
                        'filename': filename,
                        'filepath': filepath,
                        'protagonist': data.get('protagonist', {}).get('name', 'Unknown'),
                        'chapter': data.get('current_chapter', 0),
                        'last_saved': data.get('last_saved', 'Unknown'),
                        'genre': data.get('genre', 'Unknown')
                    })
                except (json.JSONDecodeError, IOError):
                    continue
        
        # Sort by last saved (most recent first)
        saves.sort(key=lambda x: x['last_saved'], reverse=True)
        return saves
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about the current playthrough"""
        return {
            "chapters_completed": self.current_chapter - 1,
            "choices_made": self.metadata.get("choices_made", 0),
            "items_collected": len(self.protagonist.inventory),
            "characters_met": len(self.protagonist.relationships),
            "facts_discovered": len(self.story_facts),
            "playtime_minutes": self.total_playtime_seconds // 60
        }