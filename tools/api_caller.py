"""
API caller tool for making HTTP requests.
Provides API calling capabilities for the AI Agent.
"""

import requests
import json
import time
from typing import Dict, Any, Optional
import logging
from tools.base_tool import BaseTool


class APICallerTool(BaseTool):
    """
    Tool for making HTTP API requests safely.
    """
    
    def __init__(self, default_timeout: int = 10, max_retries: int = 3):
        """
        Initialize the API caller tool.
        
        Args:
            default_timeout: Default timeout in seconds
            max_retries: Maximum number of retry attempts
        """
        super().__init__(
            name="api_caller",
            description="Make HTTP API requests (GET, POST) with retry logic",
            parameters={
                "url": {
                    "type": "string",
                    "description": "URL to make request to",
                    "required": True
                },
                "method": {
                    "type": "string",
                    "description": "HTTP method (GET, POST, PUT, DELETE)",
                    "required": False,
                    "default": "GET"
                },
                "headers": {
                    "type": "object",
                    "description": "HTTP headers as key-value pairs",
                    "required": False
                },
                "data": {
                    "type": "string",
                    "description": "Request body data (for POST/PUT)",
                    "required": False
                },
                "timeout": {
                    "type": "integer",
                    "description": "Request timeout in seconds (default: 10)",
                    "required": False,
                    "default": 10
                }
            }
        )
        
        self.default_timeout = default_timeout
        self.max_retries = max_retries
        
        # Blocked domains for security
        self.blocked_domains = {
            'localhost', '127.0.0.1', '0.0.0.0', '::1',
            '169.254.169.254',  # AWS metadata
            '192.168.', '10.', '172.16.', '172.17.', '172.18.', '172.19.',
            '172.20.', '172.21.', '172.22.', '172.23.', '172.24.', '172.25.',
            '172.26.', '172.27.', '172.28.', '172.29.', '172.30.', '172.31.'
        }
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute API request.
        
        Args:
            url: URL to request
            method: HTTP method
            headers: Request headers
            data: Request body
            timeout: Request timeout
            
        Returns:
            Dictionary with API response
        """
        url = kwargs.get("url", "")
        method = kwargs.get("method", "GET").upper()
        headers = kwargs.get("headers", {})
        data = kwargs.get("data", "")
        timeout = min(kwargs.get("timeout", self.default_timeout), 30)  # Max 30 seconds
        
        if not url:
            return {
                "success": False,
                "result": None,
                "error": "URL is required"
            }
        
        # Validate URL for security
        if not self._is_safe_url(url):
            return {
                "success": False,
                "result": None,
                "error": "URL is not allowed for security reasons"
            }
        
        try:
            # Make request with retry logic
            response = self._make_request_with_retry(
                url, method, headers, data, timeout
            )
            
            return {
                "success": True,
                "result": {
                    "url": url,
                    "method": method,
                    "status_code": response.status_code,
                    "headers": dict(response.headers),
                    "content": response.text,
                    "json": self._try_parse_json(response.text),
                    "size": len(response.content),
                    "encoding": response.encoding
                },
                "error": None
            }
            
        except Exception as e:
            return {
                "success": False,
                "result": None,
                "error": f"API request failed: {str(e)}"
            }
    
    def _is_safe_url(self, url: str) -> bool:
        """
        Check if URL is safe to request.
        
        Args:
            url: URL to check
            
        Returns:
            True if safe, False otherwise
        """
        import urllib.parse
        
        try:
            parsed = urllib.parse.urlparse(url)
            
            # Must be HTTP or HTTPS
            if parsed.scheme not in ['http', 'https']:
                return False
            
            # Check for blocked domains
            hostname = parsed.hostname.lower()
            for blocked in self.blocked_domains:
                if hostname == blocked or hostname.startswith(blocked):
                    return False
            
            return True
            
        except Exception:
            return False
    
    def _make_request_with_retry(self, url: str, method: str, headers: Dict[str, str], 
                                data: str, timeout: int) -> requests.Response:
        """
        Make HTTP request with retry logic.
        
        Args:
            url: URL to request
            method: HTTP method
            headers: Request headers
            data: Request body
            timeout: Request timeout
            
        Returns:
            HTTP response
        """
        last_exception = None
        
        for attempt in range(self.max_retries):
            try:
                # Prepare request parameters
                request_kwargs = {
                    'timeout': timeout,
                    'headers': headers or {}
                }
                
                # Add data for POST/PUT requests
                if method in ['POST', 'PUT', 'PATCH'] and data:
                    try:
                        # Try to parse as JSON
                        json_data = json.loads(data)
                        request_kwargs['json'] = json_data
                    except json.JSONDecodeError:
                        # Use as plain text
                        request_kwargs['data'] = data
                
                # Make request
                response = requests.request(method, url, **request_kwargs)
                
                # Check for client/server errors
                if response.status_code >= 400:
                    if attempt < self.max_retries - 1:
                        # Retry on server errors
                        if response.status_code >= 500:
                            time.sleep(2 ** attempt)  # Exponential backoff
                            continue
                        else:
                            # Don't retry on client errors
                            break
                
                return response
                
            except requests.exceptions.Timeout:
                last_exception = "Request timed out"
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                break
                
            except requests.exceptions.ConnectionError:
                last_exception = "Connection error"
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                break
                
            except Exception as e:
                last_exception = str(e)
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                break
        
        # If all retries failed
        raise Exception(f"Request failed after {self.max_retries} attempts: {last_exception}")
    
    def _try_parse_json(self, text: str) -> Optional[Dict[str, Any]]:
        """
        Try to parse text as JSON.
        
        Args:
            text: Text to parse
            
        Returns:
            Parsed JSON or None if not valid JSON
        """
        try:
            return json.loads(text)
        except (json.JSONDecodeError, TypeError):
            return None
    
    def validate_input(self, **kwargs) -> bool:
        """
        Validate API caller input parameters.
        
        Args:
            **kwargs: Parameters to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not super().validate_input(**kwargs):
            return False
        
        url = kwargs.get("url", "")
        if not isinstance(url, str) or not url.strip():
            self.logger.warning("URL must be a non-empty string")
            return False
        
        method = kwargs.get("method", "GET").upper()
        if method not in ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS']:
            self.logger.warning(f"Invalid HTTP method: {method}")
            return False
        
        timeout = kwargs.get("timeout", self.default_timeout)
        if not isinstance(timeout, int) or timeout < 1 or timeout > 30:
            self.logger.warning("Timeout must be an integer between 1 and 30 seconds")
            return False
        
        headers = kwargs.get("headers")
        if headers is not None and not isinstance(headers, dict):
            self.logger.warning("Headers must be a dictionary")
            return False
        
        data = kwargs.get("data")
        if data is not None and not isinstance(data, str):
            self.logger.warning("Data must be a string")
            return False
        
        return True
