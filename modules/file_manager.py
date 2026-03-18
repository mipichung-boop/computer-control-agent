"""
File Manager
Handles file operations with OS folder protection
"""

import os
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Union
from datetime import datetime

from config import is_path_blocked, BLOCKED_PATHS


class FileManager:
    """Manager for file operations with security checks"""

    def __init__(self):
        self.blocked_paths = BLOCKED_PATHS

    def _validate_path(self, path: str, check_blocked: bool = True) -> Dict:
        """Validate if path is safe to access"""
        path = os.path.expandvars(path)
        path = os.path.abspath(path)

        if check_blocked and is_path_blocked(path):
            return {
                "success": False,
                "message": f"❌ Access denied: {path} is in a protected system directory",
            }

        return {"success": True, "path": path}

    def list_directory(self, path: str = ".") -> Dict:
        """
        List contents of a directory

        Args:
            path: Directory path

        Returns:
            Dict with list of files and folders
        """
        validation = self._validate_path(path)
        if not validation["success"]:
            return validation

        path = validation["path"]

        try:
            items = []
            for item in os.listdir(path):
                full_path = os.path.join(path, item)
                try:
                    stat = os.stat(full_path)
                    is_dir = os.path.isdir(full_path)
                    items.append(
                        {
                            "name": item,
                            "path": full_path,
                            "type": "directory" if is_dir else "file",
                            "size": stat.st_size if not is_dir else None,
                            "modified": datetime.fromtimestamp(
                                stat.st_mtime
                            ).isoformat(),
                        }
                    )
                except:
                    pass

            # Sort: directories first, then files
            items.sort(
                key=lambda x: (0 if x["type"] == "directory" else 1, x["name"].lower())
            )

            return {"success": True, "path": path, "items": items, "count": len(items)}

        except PermissionError:
            return {"success": False, "message": f"❌ Permission denied: {path}"}
        except Exception as e:
            return {"success": False, "message": f"❌ Error listing {path}: {str(e)}"}

    def read_file(self, filepath: str, limit: int = 5000) -> Dict:
        """
        Read contents of a file

        Args:
            filepath: Path to file
            limit: Maximum characters to read

        Returns:
            Dict with file contents
        """
        validation = self._validate_path(filepath)
        if not validation["success"]:
            return validation

        filepath = validation["path"]

        try:
            if not os.path.exists(filepath):
                return {"success": False, "message": f"❌ File not found: {filepath}"}

            if not os.path.isfile(filepath):
                return {"success": False, "message": f"❌ {filepath} is not a file"}

            # Check file size
            size = os.path.getsize(filepath)
            if size > 10 * 1024 * 1024:  # 10MB limit
                return {
                    "success": False,
                    "message": f"❌ File too large ({size} bytes). Max: 10MB",
                }

            # Read text files only
            text_extensions = [
                ".txt",
                ".md",
                ".py",
                ".json",
                ".csv",
                ".log",
                ".ini",
                ".cfg",
                ".yml",
                ".yaml",
            ]
            if Path(filepath).suffix.lower() not in text_extensions:
                return {
                    "success": False,
                    "message": f"❌ Can only read text files. Extensions allowed: {', '.join(text_extensions)}",
                }

            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read(limit)
                truncated = len(content) >= limit

            return {
                "success": True,
                "path": filepath,
                "content": content,
                "truncated": truncated,
                "size": size,
            }

        except Exception as e:
            return {"success": False, "message": f"❌ Error reading file: {str(e)}"}

    def move_file(self, source: str, destination: str) -> Dict:
        """
        Move or rename a file

        Args:
            source: Source path
            destination: Destination path

        Returns:
            Dict with success status
        """
        # Validate both paths
        src_val = self._validate_path(source)
        if not src_val["success"]:
            return src_val

        dst_val = self._validate_path(destination)
        if not dst_val["success"]:
            return dst_val

        source = src_val["path"]
        destination = dst_val["path"]

        try:
            if not os.path.exists(source):
                return {"success": False, "message": f"❌ Source not found: {source}"}

            if os.path.exists(destination):
                return {
                    "success": False,
                    "message": f"❌ Destination already exists: {destination}",
                }

            shutil.move(source, destination)

            return {"success": True, "message": f"✅ Moved: {source} → {destination}"}

        except Exception as e:
            return {"success": False, "message": f"❌ Move failed: {str(e)}"}

    def copy_file(self, source: str, destination: str) -> Dict:
        """
        Copy a file

        Args:
            source: Source path
            destination: Destination path

        Returns:
            Dict with success status
        """
        src_val = self._validate_path(source)
        if not src_val["success"]:
            return src_val

        dst_val = self._validate_path(destination)
        if not dst_val["success"]:
            return dst_val

        source = src_val["path"]
        destination = dst_val["path"]

        try:
            if not os.path.exists(source):
                return {"success": False, "message": f"❌ Source not found: {source}"}

            shutil.copy2(source, destination)

            return {"success": True, "message": f"✅ Copied: {source} → {destination}"}

        except Exception as e:
            return {"success": False, "message": f"❌ Copy failed: {str(e)}"}

    def delete_file(self, filepath: str, confirm: bool = False) -> Dict:
        """
        Delete a file

        Args:
            filepath: Path to file
            confirm: If True, skip confirmation

        Returns:
            Dict with success status
        """
        validation = self._validate_path(filepath)
        if not validation["success"]:
            return validation

        filepath = validation["path"]

        try:
            if not os.path.exists(filepath):
                return {"success": False, "message": f"❌ File not found: {filepath}"}

            if not confirm:
                return {
                    "success": False,
                    "message": f"⚠️ Confirmation required to delete: {filepath}\nUse confirm=True to proceed",
                }

            os.remove(filepath)

            return {"success": True, "message": f"✅ Deleted: {filepath}"}

        except Exception as e:
            return {"success": False, "message": f"❌ Delete failed: {str(e)}"}

    def edit_text_file(self, filepath: str, content: str, mode: str = "write") -> Dict:
        """
        Edit a text file

        Args:
            filepath: Path to file
            content: New content
            mode: "write" (replace) or "append"

        Returns:
            Dict with success status
        """
        validation = self._validate_path(filepath)
        if not validation["success"]:
            return validation

        filepath = validation["path"]

        try:
            text_extensions = [
                ".txt",
                ".md",
                ".py",
                ".json",
                ".csv",
                ".log",
                ".ini",
                ".cfg",
                ".yml",
                ".yaml",
            ]
            if Path(filepath).suffix.lower() not in text_extensions:
                return {
                    "success": False,
                    "message": f"❌ Can only edit text files. Extensions: {', '.join(text_extensions)}",
                }

            file_mode = "w" if mode == "write" else "a"
            with open(filepath, file_mode, encoding="utf-8") as f:
                f.write(content)

            action = "Wrote" if mode == "write" else "Appended to"
            return {"success": True, "message": f"✅ {action} {filepath}"}

        except Exception as e:
            return {"success": False, "message": f"❌ Edit failed: {str(e)}"}

    def create_directory(self, path: str) -> Dict:
        """
        Create a new directory

        Args:
            path: Directory path

        Returns:
            Dict with success status
        """
        validation = self._validate_path(path)
        if not validation["success"]:
            return validation

        path = validation["path"]

        try:
            os.makedirs(path, exist_ok=True)

            return {"success": True, "message": f"✅ Created directory: {path}"}

        except Exception as e:
            return {"success": False, "message": f"❌ Create failed: {str(e)}"}

    def get_file_info(self, filepath: str) -> Dict:
        """
        Get information about a file

        Args:
            filepath: Path to file

        Returns:
            Dict with file info
        """
        validation = self._validate_path(filepath)
        if not validation["success"]:
            return validation

        filepath = validation["path"]

        try:
            if not os.path.exists(filepath):
                return {"success": False, "message": f"❌ Path not found: {filepath}"}

            stat = os.stat(filepath)
            is_dir = os.path.isdir(filepath)

            return {
                "success": True,
                "path": filepath,
                "type": "directory" if is_dir else "file",
                "size": stat.st_size,
                "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "accessed": datetime.fromtimestamp(stat.st_atime).isoformat(),
            }

        except Exception as e:
            return {"success": False, "message": f"❌ Error: {str(e)}"}
