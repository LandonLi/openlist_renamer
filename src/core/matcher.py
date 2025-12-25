import re
import os
from typing import List, Dict, Tuple, Optional
from src.utils.llm import LLMClient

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
        self.llm = LLMClient()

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

    def match_files(self, files: List[Dict], tmdb_episodes: List[Dict], parent_path: str = "") -> List[Dict]:
        """
        Match a list of file objects with TMDB episode objects.
        files: List of OpenList FsObject
        tmdb_episodes: List of episodes from TMDB season details
        parent_path: Current directory path (used for LLM context)
        """
        # Create a map for TMDB episodes {episode_number: episode_data}
        ep_map = {ep['episode_number']: ep for ep in tmdb_episodes}
        
        # 1. Try Regex Matching for all files
        # Store intermediate results: list of (file_obj, ep_num)
        regex_results = []
        video_files_count = 0
        
        for file_obj in files:
            if file_obj.get('is_dir'):
                regex_results.append((file_obj, None))
                continue
            
            video_files_count += 1
            ep_num = self.parse_episode_number(file_obj['name'])
            regex_results.append((file_obj, ep_num))

        # 2. Check if we need LLM Fallback
        # Condition: There are video files, and ANY of them failed to match an episode number via regex.
        # We send ALL files to LLM for context, but only apply results to the unmatched ones.
        failed_files = [f['name'] for f, ep_num in regex_results if not f.get('is_dir') and ep_num is None]
        
        llm_results = {}
        if failed_files:
            print(f"Regex matching failed for {len(failed_files)} files. Attempting LLM guess...")
            
            # Prepare list of ALL filenames for LLM to provide better context (sequences, patterns)
            all_video_filenames = [f['name'] for f, _ in regex_results if not f.get('is_dir')]
            llm_results = self.llm.guess_episode_numbers(all_video_filenames, parent_path)

        # 3. Build Final Matches
        matches = []
        for file_obj, ep_num in regex_results:
            if file_obj.get('is_dir'):
                continue
            
            # Use LLM result if regex failed and we have an LLM result
            if ep_num is None and file_obj['name'] in llm_results:
                ep_num = llm_results[file_obj['name']]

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
