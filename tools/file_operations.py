"""
File operations tool for safe file handling.
Provides file read/write capabilities for the AI Agent with security restrictions.
"""

import os
import json
import csv
from pathlib import Path
from typing import Dict, Any, List, Optional
import logging
from tools.base_tool import BaseTool


class FileOperationsTool(BaseTool):
    """
    Tool for safe file operations with security restrictions.
    """
    
    def __init__(self, data_dir: str = "./data"):
        """
        Initialize the file operations tool.
        
        Args:
            data_dir: Directory for file operations (default: ./data)
        """
        super().__init__(
            name="file_operations",
            description="Read, write, and manage files safely in the data directory",
            parameters={
                "action": {
                    "type": "string",
                    "description": "Action to perform: 'read', 'write', 'list', 'exists', 'delete'",
                    "required": True
                },
                "filename": {
                    "type": "string",
                    "description": "Name of the file to operate on",
                    "required": False
                },
                "content": {
                    "type": "string",
                    "description": "Content to write to file (for write action)",
                    "required": False
                },
                "file_type": {
                    "type": "string",
                    "description": "Type of file: 'text', 'json', 'csv'",
                    "required": False,
                    "default": "text"
                }
            }
        )
        
        self.data_dir = Path(data_dir).resolve()
        self.max_file_size = 1024 * 1024  # 1MB limit
        self.allowed_extensions = {'.txt', '.json', '.csv', '.md', '.log'}
        
        # Create data directory if it doesn't exist
        self.data_dir.mkdir(exist_ok=True)
        
        # Create .gitignore to exclude user files
        gitignore_path = self.data_dir / ".gitignore"
        if not gitignore_path.exists():
            with open(gitignore_path, 'w') as f:
                f.write("# User files - excluded from version control\n")
                f.write("*\n")
                f.write("!.gitignore\n")
                f.write("!README.md\n")
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute file operation.
        
        Args:
            action: Action to perform
            filename: Name of the file
            content: Content to write
            file_type: Type of file
            
        Returns:
            Dictionary with operation result
        """
        action = kwargs.get("action", "").lower()
        
        try:
            if action == "read":
                return self._read_file(kwargs)
            elif action == "write":
                return self._write_file(kwargs)
            elif action == "list":
                return self._list_files(kwargs)
            elif action == "exists":
                return self._check_exists(kwargs)
            elif action == "delete":
                return self._delete_file(kwargs)
            else:
                return {
                    "success": False,
                    "result": None,
                    "error": f"Unknown action: {action}. Available actions: read, write, list, exists, delete"
                }
                
        except Exception as e:
            return {
                "success": False,
                "result": None,
                "error": f"File operation failed: {str(e)}"
            }
    
    def _read_file(self, kwargs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Read file content.
        
        Args:
            kwargs: Parameters including filename and file_type
            
        Returns:
            File content
        """
        filename = kwargs.get("filename", "")
        file_type = kwargs.get("file_type", "text")
        
        if not filename:
            return {
                "success": False,
                "result": None,
                "error": "Filename is required for read operation"
            }
        
        file_path = self._get_safe_path(filename)
        if not file_path:
            return {
                "success": False,
                "result": None,
                "error": "Invalid filename or path"
            }
        
        if not file_path.exists():
            return {
                "success": False,
                "result": None,
                "error": f"File does not exist: {filename}"
            }
        
        # Check file size
        if file_path.stat().st_size > self.max_file_size:
            return {
                "success": False,
                "result": None,
                "error": f"File too large: {file_path.stat().st_size} bytes (max: {self.max_file_size})"
            }
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Parse content based on file type
            parsed_content = self._parse_content(content, file_type)
            
            return {
                "success": True,
                "result": {
                    "filename": filename,
                    "content": content,
                    "parsed_content": parsed_content,
                    "file_type": file_type,
                    "size": len(content),
                    "lines": len(content.splitlines())
                },
                "error": None
            }
            
        except Exception as e:
            return {
                "success": False,
                "result": None,
                "error": f"Failed to read file: {str(e)}"
            }
    
    def _write_file(self, kwargs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Write content to file.
        
        Args:
            kwargs: Parameters including filename, content, and file_type
            
        Returns:
            Write operation result
        """
        filename = kwargs.get("filename", "")
        content = kwargs.get("content", "")
        file_type = kwargs.get("file_type", "text")
        
        if not filename:
            return {
                "success": False,
                "result": None,
                "error": "Filename is required for write operation"
            }
        
        file_path = self._get_safe_path(filename)
        if not file_path:
            return {
                "success": False,
                "result": None,
                "error": "Invalid filename or path"
            }
        
        # Check content size
        if len(content.encode('utf-8')) > self.max_file_size:
            return {
                "success": False,
                "result": None,
                "error": f"Content too large: {len(content)} bytes (max: {self.max_file_size})"
            }
        
        try:
            # Format content based on file type
            formatted_content = self._format_content(content, file_type)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(formatted_content)
            
            return {
                "success": True,
                "result": {
                    "filename": filename,
                    "size": len(formatted_content),
                    "file_type": file_type,
                    "path": str(file_path)
                },
                "error": None
            }
            
        except Exception as e:
            return {
                "success": False,
                "result": None,
                "error": f"Failed to write file: {str(e)}"
            }
    
    def _list_files(self, kwargs: Dict[str, Any]) -> Dict[str, Any]:
        """
        List files in data directory.
        
        Args:
            kwargs: Parameters (not used for list operation)
            
        Returns:
            List of files
        """
        try:
            files = []
            for file_path in self.data_dir.iterdir():
                if file_path.is_file() and file_path.suffix in self.allowed_extensions:
                    stat = file_path.stat()
                    files.append({
                        "name": file_path.name,
                        "size": stat.st_size,
                        "modified": stat.st_mtime,
                        "extension": file_path.suffix
                    })
            
            return {
                "success": True,
                "result": {
                    "files": files,
                    "count": len(files),
                    "directory": str(self.data_dir)
                },
                "error": None
            }
            
        except Exception as e:
            return {
                "success": False,
                "result": None,
                "error": f"Failed to list files: {str(e)}"
            }
    
    def _check_exists(self, kwargs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Check if file exists.
        
        Args:
            kwargs: Parameters including filename
            
        Returns:
            File existence status
        """
        filename = kwargs.get("filename", "")
        
        if not filename:
            return {
                "success": False,
                "result": None,
                "error": "Filename is required for exists check"
            }
        
        file_path = self._get_safe_path(filename)
        if not file_path:
            return {
                "success": False,
                "result": None,
                "error": "Invalid filename or path"
            }
        
        exists = file_path.exists()
        
        return {
            "success": True,
            "result": {
                "filename": filename,
                "exists": exists,
                "path": str(file_path)
            },
            "error": None
        }
    
    def _delete_file(self, kwargs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Delete file.
        
        Args:
            kwargs: Parameters including filename
            
        Returns:
            Delete operation result
        """
        filename = kwargs.get("filename", "")
        
        if not filename:
            return {
                "success": False,
                "result": None,
                "error": "Filename is required for delete operation"
            }
        
        file_path = self._get_safe_path(filename)
        if not file_path:
            return {
                "success": False,
                "result": None,
                "error": "Invalid filename or path"
            }
        
        if not file_path.exists():
            return {
                "success": False,
                "result": None,
                "error": f"File does not exist: {filename}"
            }
        
        try:
            file_path.unlink()
            
            return {
                "success": True,
                "result": {
                    "filename": filename,
                    "deleted": True
                },
                "error": None
            }
            
        except Exception as e:
            return {
                "success": False,
                "result": None,
                "error": f"Failed to delete file: {str(e)}"
            }
    
    def _get_safe_path(self, filename: str) -> Optional[Path]:
        """
        Get safe file path within data directory.
        
        Args:
            filename: Filename to validate
            
        Returns:
            Safe Path object or None if invalid
        """
        # Basic security checks
        if not filename or '..' in filename or filename.startswith('/'):
            return None
        
        # Ensure file has allowed extension
        file_path = Path(filename)
        if file_path.suffix not in self.allowed_extensions:
            return None
        
        # Create full path within data directory
        full_path = (self.data_dir / filename).resolve()
        
        # Ensure path is within data directory
        try:
            full_path.relative_to(self.data_dir)
        except ValueError:
            return None
        
        return full_path
    
    def _parse_content(self, content: str, file_type: str) -> Any:
        """
        Parse content based on file type.
        
        Args:
            content: Raw content string
            file_type: Type of file
            
        Returns:
            Parsed content
        """
        if file_type == "json":
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                return None
        elif file_type == "csv":
            try:
                import io
                csv_reader = csv.DictReader(io.StringIO(content))
                return list(csv_reader)
            except Exception:
                return None
        else:
            return content
    
    def _format_content(self, content: str, file_type: str) -> str:
        """
        Format content based on file type.
        
        Args:
            content: Raw content string
            file_type: Type of file
            
        Returns:
            Formatted content string
        """
        if file_type == "json":
            try:
                # Try to parse and reformat JSON
                parsed = json.loads(content)
                return json.dumps(parsed, indent=2)
            except json.JSONDecodeError:
                # If not valid JSON, return as-is
                return content
        else:
            return content
    
    def validate_input(self, **kwargs) -> bool:
        """
        Validate file operation input parameters.
        
        Args:
            **kwargs: Parameters to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not super().validate_input(**kwargs):
            return False
        
        action = kwargs.get("action", "").lower()
        if action not in ["read", "write", "list", "exists", "delete"]:
            self.logger.warning(f"Invalid action: {action}")
            return False
        
        # Validate filename for operations that require it
        if action in ["read", "write", "exists", "delete"]:
            filename = kwargs.get("filename", "")
            if not filename or not isinstance(filename, str):
                self.logger.warning("Valid filename is required")
                return False
        
        # Validate file_type
        file_type = kwargs.get("file_type", "text")
        if file_type not in ["text", "json", "csv"]:
            self.logger.warning(f"Invalid file_type: {file_type}")
            return False
        
        return True
