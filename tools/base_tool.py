"""
Base tool class for the AI Agent tools system.
Provides the foundation for all tool implementations.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging
import time
from datetime import datetime


class BaseTool(ABC):
    """
    Abstract base class for all AI Agent tools.
    
    All tools must implement the execute method and can optionally
    override validate_input for custom validation logic.
    """
    
    def __init__(self, name: str, description: str, parameters: Dict[str, Any]):
        """
        Initialize the base tool.
        
        Args:
            name: Tool name (must be unique)
            description: Human-readable description of what the tool does
            parameters: Dictionary describing expected parameters
        """
        self.name = name
        self.description = description
        self.parameters = parameters
        self.logger = logging.getLogger(f"tool.{name}")
        
    @abstractmethod
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute the tool with given parameters.
        
        Returns:
            Dict with keys: success (bool), result (any), error (str)
        """
        pass
    
    def validate_input(self, **kwargs) -> bool:
        """
        Validate input parameters before execution.
        
        Args:
            **kwargs: Parameters to validate
            
        Returns:
            True if valid, False otherwise
        """
        # Basic validation - check if all required parameters are present
        required_params = [param for param, info in self.parameters.items() 
                          if info.get('required', False)]
        
        for param in required_params:
            if param not in kwargs:
                self.logger.warning(f"Missing required parameter: {param}")
                return False
                
        return True
    
    def _execute_with_logging(self, **kwargs) -> Dict[str, Any]:
        """
        Execute tool with logging and error handling.
        
        Args:
            **kwargs: Parameters for tool execution
            
        Returns:
            Standardized result dictionary
        """
        start_time = time.time()
        
        try:
            # Validate input
            if not self.validate_input(**kwargs):
                return {
                    "success": False,
                    "result": None,
                    "error": "Input validation failed"
                }
            
            # Log execution start
            self.logger.info(f"Executing {self.name} with params: {kwargs}")
            
            # Execute the tool
            result = self.execute(**kwargs)
            
            # Calculate execution time
            execution_time = time.time() - start_time
            
            # Log successful execution
            self.logger.info(f"Tool {self.name} executed successfully in {execution_time:.2f}s")
            
            # Add execution metadata
            if isinstance(result, dict):
                result["execution_time"] = execution_time
                result["timestamp"] = datetime.now().isoformat()
            
            return result
            
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"Tool {self.name} failed: {str(e)}"
            self.logger.error(error_msg)
            
            return {
                "success": False,
                "result": None,
                "error": error_msg,
                "execution_time": execution_time,
                "timestamp": datetime.now().isoformat()
            }
    
    def get_tool_info(self) -> Dict[str, Any]:
        """
        Get tool metadata for registration and documentation.
        
        Returns:
            Dictionary with tool information
        """
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
            "class": self.__class__.__name__
        }
    
    def __str__(self) -> str:
        """String representation of the tool."""
        return f"{self.name}: {self.description}"
    
    def __repr__(self) -> str:
        """Detailed representation of the tool."""
        return f"<{self.__class__.__name__}(name='{self.name}')>"
