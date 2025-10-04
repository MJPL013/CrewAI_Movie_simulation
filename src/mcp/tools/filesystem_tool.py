"""
Filesystem Tool for MCP
Provides safe file system access for reading reference materials, scripts, etc.
"""

import os
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging
import mimetypes

logger = logging.getLogger(__name__)


class FilesystemTool:
    """
    Safe filesystem access tool for MCP
    
    Features:
    - Read-only access to allowed directories
    - File type validation
    - Size limits
    - Path traversal protection
    """
    
    def __init__(
        self,
        allowed_directories: Optional[List[str]] = None,
        max_file_size: int = 10 * 1024 * 1024  # 10MB
    ):
        """
        Initialize filesystem tool
        
        Args:
            allowed_directories: List of directories that can be accessed
            max_file_size: Maximum file size to read (bytes)
        """
        self.max_file_size = max_file_size
        
        # Default allowed directories
        if allowed_directories is None:
            allowed_directories = [
                "outputs",
                "mcp_memory",
                "references",  # For reference materials
                "scripts",     # For script files
                "documents"    # For documentation
            ]
        
        # Convert to absolute paths and ensure they exist
        self.allowed_directories = []
        for dir_path in allowed_directories:
            abs_path = Path(dir_path).resolve()
            if abs_path.exists():
                self.allowed_directories.append(abs_path)
            else:
                logger.warning(f"Allowed directory does not exist: {abs_path}")
    
    def read_file(
        self,
        file_path: str,
        encoding: str = 'utf-8'
    ) -> Dict[str, Any]:
        """
        Read file contents safely
        
        Args:
            file_path: Path to file
            encoding: Text encoding (for text files)
            
        Returns:
            Dict with file contents and metadata
        """
        try:
            # Resolve to absolute path
            abs_path = Path(file_path).resolve()
            
            # Security check: ensure path is within allowed directories
            if not self._is_path_allowed(abs_path):
                return {
                    "success": False,
                    "error": "Access denied: Path not in allowed directories",
                    "allowed_directories": [str(d) for d in self.allowed_directories]
                }
            
            # Check if file exists
            if not abs_path.exists():
                return {
                    "success": False,
                    "error": f"File not found: {file_path}"
                }
            
            # Check if it's a file (not directory)
            if not abs_path.is_file():
                return {
                    "success": False,
                    "error": "Path is not a file"
                }
            
            # Check file size
            file_size = abs_path.stat().st_size
            if file_size > self.max_file_size:
                return {
                    "success": False,
                    "error": f"File too large: {file_size} bytes (max: {self.max_file_size})"
                }
            
            # Determine file type
            mime_type, _ = mimetypes.guess_type(str(abs_path))
            is_text = mime_type and mime_type.startswith('text/')
            
            # Read file
            if is_text or encoding:
                # Text file
                with open(abs_path, 'r', encoding=encoding) as f:
                    content = f.read()
                
                return {
                    "success": True,
                    "content": content,
                    "file_path": str(abs_path),
                    "file_name": abs_path.name,
                    "file_size": file_size,
                    "mime_type": mime_type,
                    "is_text": True
                }
            else:
                # Binary file - return base64 encoded
                import base64
                with open(abs_path, 'rb') as f:
                    content = base64.b64encode(f.read()).decode('utf-8')
                
                return {
                    "success": True,
                    "content": content,
                    "file_path": str(abs_path),
                    "file_name": abs_path.name,
                    "file_size": file_size,
                    "mime_type": mime_type,
                    "is_text": False,
                    "encoding": "base64"
                }
                
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def list_directory(
        self,
        directory_path: str,
        recursive: bool = False,
        file_pattern: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        List directory contents
        
        Args:
            directory_path: Path to directory
            recursive: Whether to list recursively
            file_pattern: Optional glob pattern (e.g., "*.json")
            
        Returns:
            Dict with directory listing
        """
        try:
            # Resolve to absolute path
            abs_path = Path(directory_path).resolve()
            
            # Security check
            if not self._is_path_allowed(abs_path):
                return {
                    "success": False,
                    "error": "Access denied: Path not in allowed directories"
                }
            
            # Check if directory exists
            if not abs_path.exists():
                return {
                    "success": False,
                    "error": f"Directory not found: {directory_path}"
                }
            
            if not abs_path.is_dir():
                return {
                    "success": False,
                    "error": "Path is not a directory"
                }
            
            # List files
            files = []
            directories = []
            
            if recursive:
                pattern = f"**/{file_pattern}" if file_pattern else "**/*"
                paths = abs_path.glob(pattern)
            else:
                pattern = file_pattern if file_pattern else "*"
                paths = abs_path.glob(pattern)
            
            for path in paths:
                if path.is_file():
                    files.append({
                        "name": path.name,
                        "path": str(path),
                        "size": path.stat().st_size,
                        "modified": path.stat().st_mtime
                    })
                elif path.is_dir():
                    directories.append({
                        "name": path.name,
                        "path": str(path)
                    })
            
            return {
                "success": True,
                "directory": str(abs_path),
                "files": files,
                "directories": directories,
                "total_files": len(files),
                "total_directories": len(directories)
            }
            
        except Exception as e:
            logger.error(f"Error listing directory {directory_path}: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def search_files(
        self,
        directory_path: str,
        search_term: str,
        file_extensions: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Search for files containing text
        
        Args:
            directory_path: Directory to search in
            search_term: Text to search for
            file_extensions: Optional list of extensions (e.g., ['.txt', '.md'])
            
        Returns:
            Dict with search results
        """
        try:
            abs_path = Path(directory_path).resolve()
            
            if not self._is_path_allowed(abs_path):
                return {
                    "success": False,
                    "error": "Access denied"
                }
            
            results = []
            
            # Search in all files
            for file_path in abs_path.rglob("*"):
                if not file_path.is_file():
                    continue
                
                # Check extension filter
                if file_extensions and file_path.suffix not in file_extensions:
                    continue
                
                # Check file size
                if file_path.stat().st_size > self.max_file_size:
                    continue
                
                # Try to read and search
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        
                        if search_term.lower() in content.lower():
                            # Find line numbers
                            lines = content.split('\n')
                            matching_lines = [
                                (i + 1, line)
                                for i, line in enumerate(lines)
                                if search_term.lower() in line.lower()
                            ]
                            
                            results.append({
                                "file": str(file_path),
                                "file_name": file_path.name,
                                "matches": len(matching_lines),
                                "matching_lines": matching_lines[:5]  # Limit to 5 lines
                            })
                except:
                    # Skip files that can't be read as text
                    continue
            
            return {
                "success": True,
                "search_term": search_term,
                "directory": str(abs_path),
                "results": results,
                "total_matches": len(results)
            }
            
        except Exception as e:
            logger.error(f"Error searching files: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_file_metadata(self, file_path: str) -> Dict[str, Any]:
        """
        Get file metadata without reading contents
        
        Args:
            file_path: Path to file
            
        Returns:
            Dict with file metadata
        """
        try:
            abs_path = Path(file_path).resolve()
            
            if not self._is_path_allowed(abs_path):
                return {
                    "success": False,
                    "error": "Access denied"
                }
            
            if not abs_path.exists():
                return {
                    "success": False,
                    "error": "File not found"
                }
            
            stats = abs_path.stat()
            mime_type, _ = mimetypes.guess_type(str(abs_path))
            
            return {
                "success": True,
                "file_name": abs_path.name,
                "file_path": str(abs_path),
                "file_size": stats.st_size,
                "created": stats.st_ctime,
                "modified": stats.st_mtime,
                "mime_type": mime_type,
                "extension": abs_path.suffix,
                "is_text": mime_type and mime_type.startswith('text/')
            }
            
        except Exception as e:
            logger.error(f"Error getting metadata for {file_path}: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _is_path_allowed(self, path: Path) -> bool:
        """
        Check if path is within allowed directories
        
        Args:
            path: Path to check
            
        Returns:
            True if path is allowed
        """
        try:
            abs_path = path.resolve()
            
            # Check if path is within any allowed directory
            for allowed_dir in self.allowed_directories:
                try:
                    # Check if path is relative to allowed directory
                    abs_path.relative_to(allowed_dir)
                    return True
                except ValueError:
                    # Path is not relative to this allowed directory
                    continue
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking path permission: {e}")
            return False
    
    def get_allowed_directories(self) -> List[str]:
        """Get list of allowed directories"""
        return [str(d) for d in self.allowed_directories]