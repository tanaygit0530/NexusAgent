import os
import json
import google.generativeai as genai
from typing import Optional
from dotenv import load_dotenv
from schemas import AIExtractionResult

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

class AIService:
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-1.5-flash')

    async def extract_issue_details(self, text: str) -> Optional[AIExtractionResult]:
        prompt = f"""
        Analyze the following IT support request and extract details in JSON format.
        
        Input: "{text}"
        
        Strictly use the following JSON schema:
        {{
            "category": "Network | Hardware | Software | Access | General",
            "description": "Concise summary of the problem",
            "priority": "High | Medium | Low",
            "sentiment": "Positive | Neutral | Negative",
            "is_valid_it_request": boolean
        }}
        
        Return ONLY the valid JSON object.
        """
        
        try:
            response = self.model.generate_content(prompt)
            # Find the JSON block in case Gemini wraps it in markdown
            content = response.text.strip()
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            data = json.loads(content)
            return AIExtractionResult(**data)
        except Exception as e:
            print(f"AI Extraction Error: {e}")
            return None

ai_service = AIService()
