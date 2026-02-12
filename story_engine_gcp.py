# story_engine_gcp.py
import vertexai
from vertexai.generative_models import GenerativeModel, ChatSession
import os
from typing import List, Dict, Optional

class StoryEngineGCP:
    def __init__(self, project_id: str, location: str = "us-central1"):
        # Initialize Vertex AI
        vertexai.init(project=project_id, location=location)
        
        # Using Gemini model
        self.model = GenerativeModel("gemini-2.0-flash-lite-001")
        self.chat_session: Optional[ChatSession] = None
        self.system_instruction = None
        
    def initialize_story(self, story_context: Dict):
        """Initialize chat with system instructions"""
        self.system_instruction = f"""You are a creative storytelling engine. 

Story context:
- Genre: {story_context.get('genre', 'fantasy')}
- Protagonist: {story_context.get('protagonist', {})}
- Current situation: {story_context.get('situation', '')}

Generate engaging narrative that:
1. Continues naturally from previous events
2. Incorporates the user's choice if provided
3. Ends with 2-4 meaningful choices for what happens next
4. Format choices as: [CHOICE 1: description], [CHOICE 2: description], etc.

Keep responses concise but vivid (200-400 words per scene).
"""
        
        # Create new chat session with system instruction
        self.chat_session = self.model.start_chat()
        
    def generate_scene(self, 
                       story_context: Dict,
                       user_choice: str = None) -> str:
        
        # Initialize chat if not already done
        if self.chat_session is None:
            self.initialize_story(story_context)
        
        # Build user message
        if user_choice:
            user_message = f"""Story context: {self.system_instruction}

The protagonist chooses to: {user_choice}

Continue the story based on this choice."""
        else:
            user_message = f"""{self.system_instruction}

Begin the story."""
        
        # Generate response
        response = self.chat_session.send_message(user_message)
        
        return response.text
    
    def parse_choices(self, narrative: str) -> List[str]:
        """Extract choices from narrative text"""
        choices = []
        lines = narrative.split('\n')
        
        for line in lines:
            if '[CHOICE' in line.upper():
                # Extract text between brackets
                start = line.find(':') + 1
                end = line.find(']')
                if start > 0 and end > start:
                    choices.append(line[start:end].strip())
        
        return choices
    
    def reset_conversation(self):
        """Reset chat session for new story"""
        self.chat_session = None