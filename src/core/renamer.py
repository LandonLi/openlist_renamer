import os

class NameFormatter:
    """
    Logic for generating the final normalized filename.
    """

    def __init__(self, template: str = "{series_name} - S{season:02d}E{episode:02d} - {title}{ext}"):
        self.template = template

    def generate_name(self, series_name: str, season: int, episode_info: dict, original_filename: str) -> str:
        """
        Generate the new filename based on metadata.
        """
        if not episode_info:
            return original_filename

        # Extract extension from original_filename (e.g., '.mp4')
        ext = os.path.splitext(original_filename)[1]
        
        # episode_info is from TMDB, contains 'episode_number' and 'name'
        new_name = self.template.format(
            series_name=series_name,
            season=season,
            episode=episode_info.get('episode_number', 0),
            title=episode_info.get('name', ''),
            ext=ext
        )
        
        # Clean filename for filesystem safety (basic)
        invalid_chars = '<>:"/\|?*'
        for char in invalid_chars:
            new_name = new_name.replace(char, ' ')
            
        return new_name
