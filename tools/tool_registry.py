"""
Tool registry for managing all AI Agent tools.
Provides centralized tool management and execution.
"""

import logging
from typing import Dict, Any, List, Optional, Type
from tools.base_tool import BaseTool


class ToolRegistry:
    """
    Registry for managing and executing AI Agent tools.
    """
    
    def __init__(self):
        """
        Initialize the tool registry.
        """
        self.tools: Dict[str, BaseTool] = {}
        self.logger = logging.getLogger("tool_registry")
        
        # Auto-register all available tools
        self._auto_register_tools()
    
    def register_tool(self, tool: BaseTool) -> bool:
        """
        Register a tool in the registry.
        
        Args:
            tool: Tool instance to register
            
        Returns:
            True if registered successfully, False otherwise
        """
        if not isinstance(tool, BaseTool):
            self.logger.error(f"Tool must be an instance of BaseTool, got {type(tool)}")
            return False
        
        if tool.name in self.tools:
            self.logger.warning(f"Tool '{tool.name}' is already registered, overwriting")
        
        self.tools[tool.name] = tool
        self.logger.info(f"Registered tool: {tool.name}")
        return True
    
    def get_tool(self, name: str) -> Optional[BaseTool]:
        """
        Get a tool by name.
        
        Args:
            name: Tool name
            
        Returns:
            Tool instance or None if not found
        """
        return self.tools.get(name)
    
    def list_tools(self) -> List[Dict[str, Any]]:
        """
        Get list of all registered tools with metadata.
        
        Returns:
            List of tool information dictionaries
        """
        return [tool.get_tool_info() for tool in self.tools.values()]
    
    def execute_tool(self, name: str, **kwargs) -> Dict[str, Any]:
        """
        Execute a tool by name with parameters.
        
        Args:
            name: Tool name
            **kwargs: Parameters for tool execution
            
        Returns:
            Tool execution result
        """
        tool = self.get_tool(name)
        if not tool:
            return {
                "success": False,
                "result": None,
                "error": f"Tool '{name}' not found. Available tools: {list(self.tools.keys())}"
            }
        
        try:
            # Execute tool with logging
            self.logger.info(f"Executing tool '{name}' with parameters: {kwargs}")
            result = tool._execute_with_logging(**kwargs)
            
            # Log execution result
            if result.get("success"):
                self.logger.info(f"Tool '{name}' executed successfully")
            else:
                self.logger.warning(f"Tool '{name}' failed: {result.get('error')}")
            
            return result
            
        except Exception as e:
            error_msg = f"Tool execution error: {str(e)}"
            self.logger.error(error_msg)
            return {
                "success": False,
                "result": None,
                "error": error_msg
            }
    
    def get_tool_descriptions(self) -> str:
        """
        Get formatted descriptions of all tools for LLM context.
        
        Returns:
            Formatted string with tool descriptions
        """
        descriptions = []
        
        for tool in self.tools.values():
            info = tool.get_tool_info()
            desc = f"Tool: {info['name']}\n"
            desc += f"Description: {info['description']}\n"
            desc += f"Parameters: {info['parameters']}\n"
            descriptions.append(desc)
        
        return "\n".join(descriptions)
    
    def get_available_tools(self) -> List[str]:
        """
        Get list of available tool names.
        
        Returns:
            List of tool names
        """
        return list(self.tools.keys())
    
    def is_tool_available(self, name: str) -> bool:
        """
        Check if a tool is available.
        
        Args:
            name: Tool name to check
            
        Returns:
            True if tool is available, False otherwise
        """
        return name in self.tools
    
    def _auto_register_tools(self):
        """
        Automatically register all available tools.
        """
        try:
            # Import and register web search tool
            from tools.web_search import GoogleSearchTool
            search_tool = GoogleSearchTool()
            self.register_tool(search_tool)
            
        except ImportError as e:
            self.logger.warning(f"Could not import web search tool: {e}")
        except Exception as e:
            self.logger.warning(f"Error initializing web search tool: {e}")
        
        try:
            # Import and register calculator tool
            from tools.calculator import CalculatorTool
            calc_tool = CalculatorTool()
            self.register_tool(calc_tool)
            
        except ImportError as e:
            self.logger.warning(f"Could not import calculator tool: {e}")
        except Exception as e:
            self.logger.warning(f"Error initializing calculator tool: {e}")
        
        try:
            # Import and register datetime tool
            from tools.datetime_tool import DateTimeTool
            datetime_tool = DateTimeTool()
            self.register_tool(datetime_tool)
            
        except ImportError as e:
            self.logger.warning(f"Could not import datetime tool: {e}")
        except Exception as e:
            self.logger.warning(f"Error initializing datetime tool: {e}")
        
        try:
            # Import and register file operations tool
            from tools.file_operations import FileOperationsTool
            file_tool = FileOperationsTool()
            self.register_tool(file_tool)
            
        except ImportError as e:
            self.logger.warning(f"Could not import file operations tool: {e}")
        except Exception as e:
            self.logger.warning(f"Error initializing file operations tool: {e}")
        
        try:
            # Import and register code executor tool
            from tools.code_executor import CodeExecutorTool
            code_tool = CodeExecutorTool()
            self.register_tool(code_tool)
            
        except ImportError as e:
            self.logger.warning(f"Could not import code executor tool: {e}")
        except Exception as e:
            self.logger.warning(f"Error initializing code executor tool: {e}")
        
        try:
            # Import and register API caller tool
            from tools.api_caller import APICallerTool
            api_tool = APICallerTool()
            self.register_tool(api_tool)
            
        except ImportError as e:
            self.logger.warning(f"Could not import API caller tool: {e}")
        except Exception as e:
            self.logger.warning(f"Error initializing API caller tool: {e}")
        
        self.logger.info(f"Auto-registered {len(self.tools)} tools: {list(self.tools.keys())}")
    
    def get_tool_usage_stats(self) -> Dict[str, Any]:
        """
        Get usage statistics for all tools.
        
        Returns:
            Dictionary with usage statistics
        """
        stats = {
            "total_tools": len(self.tools),
            "tool_names": list(self.tools.keys()),
            "tools_info": self.list_tools()
        }
        
        return stats
    
    def __str__(self) -> str:
        """String representation of the registry."""
        return f"ToolRegistry({len(self.tools)} tools: {list(self.tools.keys())})"
    
    def __repr__(self) -> str:
        """Detailed representation of the registry."""
        return f"<ToolRegistry(tools={list(self.tools.keys())})>"
