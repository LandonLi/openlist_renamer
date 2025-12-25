import requests
import json
from typing import List, Dict, Optional
from src.utils.config import Config

class LLMClient:
    def __init__(self):
        self.api_key = Config.LLM_API_KEY
        self.base_url = Config.LLM_BASE_URL.rstrip('/')
        self.model = Config.LLM_MODEL
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    def guess_episode_numbers(self, file_names: List[str], parent_dir: str) -> Dict[str, Optional[int]]:
        """
        Send filenames to LLM to guess episode numbers.
        Returns a dictionary mapping filename -> episode_number (int) or None.
        """
        if not self.api_key:
            print("Warning: LLM_API_KEY not set. Skipping LLM fallback.")
            return {name: None for name in file_names}

        prompt = self._construct_prompt(file_names, parent_dir)
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are a helpful file naming parser. You extract episode numbers from video filenames."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.1
        }

        try:
            response = requests.post(f"{self.base_url}/chat/completions", headers=self.headers, json=payload, timeout=30)
            response.raise_for_status()
            data = response.json()
            content = data['choices'][0]['message']['content']
            return self._parse_response(content, file_names)
        except Exception as e:
            print(f"Error calling LLM: {e}")
            return {name: None for name in file_names}

    def _construct_prompt(self, file_names: List[str], parent_dir: str) -> str:
        files_str = "\n".join(f"- {name}" for name in file_names)
        return f"""
I have a list of video files in the directory: \"{parent_dir}\".
Please identify the episode number for each file.

Files:
{files_str}

Return a JSON object where the keys are the exact filenames provided and the values are the integer episode numbers. 
If a file does not contain an episode number or you are unsure, set the value to null.
Do not explain. Return ONLY the JSON string.
Example format:
{{
  "video_01.mp4": 1,
  "opening.mp4": null
}}
"""

    def _parse_response(self, content: str, file_names: List[str]) -> Dict[str, Optional[int]]:
        # Cleanup code blocks if present
        cleaned_content = content.strip()
        if cleaned_content.startswith("```json"):
            cleaned_content = cleaned_content[7:]
        if cleaned_content.startswith("```"):
            cleaned_content = cleaned_content[3:]
        if cleaned_content.endswith("```"):
            cleaned_content = cleaned_content[:-3]
        
        try:
            result = json.loads(cleaned_content)
            # Validate keys and types
            parsed = {}
            for name in file_names:
                val = result.get(name)
                if isinstance(val, int):
                    parsed[name] = val
                else:
                    parsed[name] = None
            return parsed
        except json.JSONDecodeError:
            print(f"Failed to parse LLM response as JSON: {content}")
            return {name: None for name in file_names}