import requests
import json
from typing import List, Dict, Optional

class OpenListClient:
    """
    Interface for interacting with the OpenList API.
    """

    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self.token = None
        self.current_path = "/"
        self.session = requests.Session()

    def login(self, username: str, password: str, otp_code: str = "") -> bool:
        """
        Authenticate with the OpenList API.
        """
        url = f"{self.base_url}/api/auth/login"
        payload = {
            "username": username,
            "password": password,
            "otp_code": otp_code
        }
        headers = {
            'Content-Type': 'application/json'
        }

        try:
            response = self.session.post(url, headers=headers, json=payload)
            data = response.json()
            
            if data.get("code") == 200:
                self.token = data.get("data", {}).get("token")
                # Based on the API spec: "Include the token directly (without 'Bearer' prefix)"
                self.session.headers.update({'Authorization': self.token})
                return True
            else:
                return False
        except Exception:
            return False

    def list_directory(self, path: str = "/", password: str = "", page: int = 1, per_page: int = 100) -> List[Dict]:
        """
        List files and folders in a specific path using /api/fs/list.
        Returns a list of FsObject dictionaries.
        """
        url = f"{self.base_url}/api/fs/list"
        payload = {
            "path": path,
            "password": password,
            "page": page,
            "per_page": per_page,
            "refresh": False
        }

        try:
            response = self.session.post(url, json=payload)
            data = response.json()
            
            if data.get("code") == 200:
                # data.data.content contains the list of files
                return data.get("data", {}).get("content", [])
            else:
                return []
        except Exception:
            return []

    def navigate(self, folder_name: str):
        """
        Update the current path context.
        """
        if folder_name == "..":
            if self.current_path != "/":
                parts = self.current_path.rstrip('/').split('/')
                self.current_path = "/".join(parts[:-1]) or "/"
        else:
            self.current_path = f"{self.current_path.rstrip('/')}/{folder_name}"

    def batch_rename(self, src_dir: str, rename_pairs: List[Dict[str, str]]) -> bool:
        """
        Batch rename files in a directory.
        rename_pairs: List of {"src_name": "old.mp4", "new_name": "new.mp4"}
        """
        url = f"{self.base_url}/api/fs/batch_rename"
        payload = {
            "src_dir": src_dir,
            "rename_objects": rename_pairs
        }

        try:
            response = self.session.post(url, json=payload)
            data = response.json()
            return data.get("code") == 200
        except Exception:
            return False

    def rename_file(self, file_path: str, new_name: str) -> bool:
        """
        Rename a single file using the batch API for simplicity.
        """
        import os
        src_dir = os.path.dirname(file_path)
        src_name = os.path.basename(file_path)
        return self.batch_rename(src_dir, [{"src_name": src_name, "new_name": new_name}])
