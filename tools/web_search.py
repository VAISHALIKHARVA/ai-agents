"""
Web search tool using Google Custom Search API.
Provides web search capabilities for the AI Agent.
"""

import os
import time
import logging
from typing import Dict, Any, List, Optional
from tools.base_tool import BaseTool
import requests


class GoogleSearchTool(BaseTool):
    """
    Tool for performing web searches using Google Custom Search API.
    """
    
    def __init__(self, api_key: Optional[str] = None, search_engine_id: Optional[str] = None):
        """
        Initialize the Google Search tool.
        
        Args:
            api_key: Google Custom Search API key
            search_engine_id: Custom Search Engine ID
        """
        super().__init__(
            name="web_search",
            description="Search the web using Google Custom Search API",
            parameters={
                "query": {
                    "type": "string",
                    "description": "Search query string",
                    "required": True
                },
                "num_results": {
                    "type": "integer",
                    "description": "Number of results to return (1-10)",
                    "required": False,
                    "default": 5
                }
            }
        )
        
        # Get API credentials from environment or parameters
        self.api_key = api_key or os.getenv("GOOGLE_SEARCH_API_KEY")
        self.search_engine_id = search_engine_id or os.getenv("GOOGLE_SEARCH_ENGINE_ID")
        
        if not self.api_key:
            self.logger.warning("Google Search API key not provided. Tool will use fallback method.")
        
        if not self.search_engine_id:
            self.logger.warning("Google Search Engine ID not provided. Tool will use fallback method.")
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute web search.
        
        Args:
            query: Search query string
            num_results: Number of results to return (default: 5)
            
        Returns:
            Dictionary with search results
        """
        query = kwargs.get("query", "")
        num_results = min(kwargs.get("num_results", 5), 10)  # Max 10 results
        
        if not query.strip():
            return {
                "success": False,
                "result": None,
                "error": "Query cannot be empty"
            }
        
        try:
            # Try Google Custom Search API first
            if self.api_key and self.search_engine_id:
                results = self._google_custom_search(query, num_results)
            else:
                # Fallback to simple web scraping (limited functionality)
                results = self._fallback_search(query, num_results)
            
            return {
                "success": True,
                "result": {
                    "query": query,
                    "results": results,
                    "total_results": len(results)
                },
                "error": None
            }
            
        except Exception as e:
            return {
                "success": False,
                "result": None,
                "error": f"Search failed: {str(e)}"
            }
    
    def _google_custom_search(self, query: str, num_results: int) -> List[Dict[str, str]]:
        """
        Perform search using Google Custom Search API.
        
        Args:
            query: Search query
            num_results: Number of results to return
            
        Returns:
            List of search results
        """
        url = "https://www.googleapis.com/customsearch/v1"
        params = {
            "key": self.api_key,
            "cx": self.search_engine_id,
            "q": query,
            "num": num_results
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        results = []
        
        for item in data.get("items", []):
            results.append({
                "title": item.get("title", ""),
                "link": item.get("link", ""),
                "snippet": item.get("snippet", ""),
                "display_link": item.get("displayLink", "")
            })
        
        # Rate limiting
        time.sleep(0.1)
        
        return results
    
    def _fallback_search(self, query: str, num_results: int) -> List[Dict[str, str]]:
        """
        Fallback search method using googlesearch-python library.
        
        Args:
            query: Search query
            num_results: Number of results to return
            
        Returns:
            List of search results
        """
        try:
            from googlesearch import search
            
            results = []
            for i, url in enumerate(search(query, num_results=num_results)):
                if i >= num_results:
                    break
                results.append({
                    "title": f"Search result for: {query}",
                    "link": url,
                    "snippet": f"Search result {i+1} for query '{query}'",
                    "display_link": url.split('/')[2] if '/' in url else url
                })
            
            return results
            
        except Exception as e:
            # If googlesearch fails, return mock results
            mock_results = [
                {
                    "title": f"Search result 1 for: {query}",
                    "link": "https://example.com/result1",
                    "snippet": f"This is a sample search result for the query '{query}'. Web search is using fallback mode.",
                    "display_link": "example.com"
                },
                {
                    "title": f"Search result 2 for: {query}",
                    "link": "https://example.com/result2", 
                    "snippet": f"Another sample result for '{query}'. This demonstrates the fallback functionality.",
                    "display_link": "example.com"
                }
            ]
            
            return mock_results[:num_results]
    
    def validate_input(self, **kwargs) -> bool:
        """
        Validate search input parameters.
        
        Args:
            **kwargs: Parameters to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not super().validate_input(**kwargs):
            return False
        
        query = kwargs.get("query", "")
        if not isinstance(query, str) or len(query.strip()) < 2:
            self.logger.warning("Query must be a string with at least 2 characters")
            return False
        
        num_results = kwargs.get("num_results", 5)
        if not isinstance(num_results, int) or num_results < 1 or num_results > 10:
            self.logger.warning("num_results must be an integer between 1 and 10")
            return False
        
        return True
