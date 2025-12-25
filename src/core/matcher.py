import re
import os
from typing import List, Dict, Tuple, Optional

class EpisodeMatcher:
    """
    Logic for matching local files to TMDB episode data.
    """

    def __init__(self):
        # Optimized regex patterns for various naming conventions
        self.patterns = [
            re.compile(r'[sS]\d+[eE](\d+)'),            # S01E01
            re.compile(r'\[(\d+)\]'),                   # [01]
            re.compile(r' - (\d+)(?: |\[|\.)'),         # - 01 
            re.compile(r'第(\d+)集'),                    # 第01集
            re.compile(r'(?:^| )(\d{1,3})(?:\.|\d| |$)'), # Pure numbers like 01.mp4
        ]

    def parse_episode_number(self, filename: str) -> Optional[int]:
        """
        Extract the episode number from a filename using multiple patterns.
        """
        # Remove extension first
        name_without_ext = os.path.splitext(filename)[0]
        
        for pattern in self.patterns:
            match = pattern.search(name_without_ext)
            if match:
                try:
                    return int(match.group(1))
                except (ValueError, IndexError):
                    continue
        return None

    def match_files(self, files: List[Dict], tmdb_episodes: List[Dict]) -> List[Dict]:
        """
        Match a list of file objects with TMDB episode objects.
        files: List of OpenList FsObject
        tmdb_episodes: List of episodes from TMDB season details
        """
        # Create a map for TMDB episodes {episode_number: episode_data}
        ep_map = {ep['episode_number']: ep for ep in tmdb_episodes}
        
        matches = []
        for file_obj in files:
            if file_obj.get('is_dir'):
                continue
                
            ep_num = self.parse_episode_number(file_obj['name'])
            if ep_num is not None and ep_num in ep_map:
                matches.append({
                    'file': file_obj,
                    'episode': ep_map[ep_num]
                })
            else:
                # No match found for this file
                matches.append({
                    'file': file_obj,
                    'episode': None
                })
        
        return matches
