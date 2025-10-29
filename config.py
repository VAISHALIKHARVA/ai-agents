"""
Configuration management for AI Agent system.
Handles API keys, tool settings, and system configuration.
"""

import os
from typing import Dict, Any, Optional


class Config:
    """
    Configuration manager for the AI Agent system.
    """
    
    def __init__(self):
        """
        Initialize configuration with environment variables and defaults.
        """
        # API Keys
        self.gemini_api_key = os.getenv("GEMINI_API_KEY", "AIzaSyDNbwBE17Bt-DeSpg7U2aVT4RJM1yAKj-k")
        self.google_search_api_key = os.getenv("GOOGLE_SEARCH_API_KEY", "")
        self.google_search_engine_id = os.getenv("GOOGLE_SEARCH_ENGINE_ID", "")
        
        # Model Settings
        self.default_model = os.getenv("DEFAULT_MODEL", "gemini-2.0-flash")
        self.available_models = [
            "gemini-2.0-flash",
            "gemini-2.5-flash", 
            "gemini-2.0-pro"
        ]
        
        # Tool Settings
        self.tool_settings = {
            "web_search": {
                "max_results": int(os.getenv("WEB_SEARCH_MAX_RESULTS", "10")),
                "timeout": int(os.getenv("WEB_SEARCH_TIMEOUT", "10")),
                "rate_limit_delay": float(os.getenv("WEB_SEARCH_RATE_LIMIT", "0.1"))
            },
            "calculator": {
                "max_precision": int(os.getenv("CALCULATOR_MAX_PRECISION", "10")),
                "timeout": int(os.getenv("CALCULATOR_TIMEOUT", "5"))
            },
            "datetime": {
                "default_timezone": os.getenv("DEFAULT_TIMEZONE", "UTC"),
                "supported_timezones": [
                    "UTC", "US/Eastern", "US/Pacific", "US/Central", "US/Mountain",
                    "Europe/London", "Europe/Paris", "Asia/Tokyo", "Asia/Kolkata",
                    "Australia/Sydney"
                ]
            },
            "file_operations": {
                "data_directory": os.getenv("DATA_DIRECTORY", "./data"),
                "max_file_size": int(os.getenv("MAX_FILE_SIZE", "1048576")),  # 1MB
                "allowed_extensions": [".txt", ".json", ".csv", ".md", ".log"],
                "create_backup": os.getenv("CREATE_BACKUP", "false").lower() == "true"
            },
            "code_executor": {
                "timeout": int(os.getenv("CODE_EXECUTOR_TIMEOUT", "5")),
                "max_memory": int(os.getenv("CODE_EXECUTOR_MAX_MEMORY", "52428800")),  # 50MB
                "allowed_modules": [
                    "math", "random", "datetime", "json", "re", "time", "logging"
                ],
                "blocked_modules": [
                    "os", "sys", "subprocess", "importlib", "shutil", "glob",
                    "pathlib", "tempfile", "zipfile", "socket", "urllib", "http",
                    "ftplib", "smtplib", "pickle", "marshal", "shelve", "dbm",
                    "sqlite3", "multiprocessing", "threading", "concurrent",
                    "ctypes", "cffi", "cProfile", "pstats"
                ]
            },
            "api_caller": {
                "timeout": int(os.getenv("API_CALLER_TIMEOUT", "10")),
                "max_retries": int(os.getenv("API_CALLER_MAX_RETRIES", "3")),
                "retry_delay": float(os.getenv("API_CALLER_RETRY_DELAY", "1.0")),
                "blocked_domains": [
                    "localhost", "127.0.0.1", "0.0.0.0", "::1",
                    "169.254.169.254", "192.168.", "10.", "172.16."
                ]
            }
        }
        
        # Agent Settings
        self.agent_settings = {
            "react_agent": {
                "max_iterations": int(os.getenv("REACT_MAX_ITERATIONS", "5")),
                "thinking_timeout": int(os.getenv("REACT_THINKING_TIMEOUT", "30"))
            },
            "plan_execute_agent": {
                "max_replan_attempts": int(os.getenv("PLAN_MAX_REPLAN_ATTEMPTS", "1")),
                "step_timeout": int(os.getenv("PLAN_STEP_TIMEOUT", "60")),
                "max_plan_steps": int(os.getenv("PLAN_MAX_STEPS", "10"))
            }
        }
        
        # UI Settings
        self.ui_settings = {
            "page_title": "AI Agent with Tools",
            "page_icon": "🤖",
            "layout": "wide",
            "sidebar_state": "expanded",
            "max_conversation_history": int(os.getenv("MAX_CONVERSATION_HISTORY", "20")),
            "show_thinking_process": os.getenv("SHOW_THINKING_PROCESS", "true").lower() == "true",
            "show_tool_execution": os.getenv("SHOW_TOOL_EXECUTION", "true").lower() == "true"
        }
        
        # Logging Settings
        self.logging_settings = {
            "level": os.getenv("LOG_LEVEL", "INFO"),
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            "file": os.getenv("LOG_FILE", "ai_agent.log"),
            "max_size": int(os.getenv("LOG_MAX_SIZE", "10485760")),  # 10MB
            "backup_count": int(os.getenv("LOG_BACKUP_COUNT", "5"))
        }
    
    def get_tool_config(self, tool_name: str) -> Dict[str, Any]:
        """
        Get configuration for a specific tool.
        
        Args:
            tool_name: Name of the tool
            
        Returns:
            Tool configuration dictionary
        """
        return self.tool_settings.get(tool_name, {})
    
    def get_agent_config(self, agent_name: str) -> Dict[str, Any]:
        """
        Get configuration for a specific agent.
        
        Args:
            agent_name: Name of the agent
            
        Returns:
            Agent configuration dictionary
        """
        return self.agent_settings.get(agent_name, {})
    
    def validate_config(self) -> Dict[str, Any]:
        """
        Validate configuration and return validation results.
        
        Returns:
            Validation results dictionary
        """
        validation_results = {
            "valid": True,
            "warnings": [],
            "errors": []
        }
        
        # Check API keys
        if self.gemini_api_key == "YOUR_GEMINI_API_KEY":
            validation_results["warnings"].append("Gemini API key not configured")
        
        if not self.google_search_api_key:
            validation_results["warnings"].append("Google Search API key not configured - web search will use fallback")
        
        if not self.google_search_engine_id:
            validation_results["warnings"].append("Google Search Engine ID not configured - web search will use fallback")
        
        # Check data directory
        data_dir = self.tool_settings["file_operations"]["data_directory"]
        if not os.path.exists(data_dir):
            try:
                os.makedirs(data_dir, exist_ok=True)
                validation_results["warnings"].append(f"Created data directory: {data_dir}")
            except Exception as e:
                validation_results["errors"].append(f"Cannot create data directory: {str(e)}")
                validation_results["valid"] = False
        
        # Check model availability
        if self.default_model not in self.available_models:
            validation_results["warnings"].append(f"Default model {self.default_model} may not be available")
        
        return validation_results
    
    def get_environment_info(self) -> Dict[str, Any]:
        """
        Get environment information for debugging.
        
        Returns:
            Environment information dictionary
        """
        return {
            "python_version": os.sys.version,
            "working_directory": os.getcwd(),
            "environment_variables": {
                "GEMINI_API_KEY": "***" if self.gemini_api_key != "YOUR_GEMINI_API_KEY" else "Not set",
                "GOOGLE_SEARCH_API_KEY": "***" if self.google_search_api_key else "Not set",
                "GOOGLE_SEARCH_ENGINE_ID": "***" if self.google_search_engine_id else "Not set"
            },
            "config_file": __file__
        }
    
    def update_setting(self, category: str, key: str, value: Any) -> bool:
        """
        Update a configuration setting.
        
        Args:
            category: Configuration category (tool_settings, agent_settings, etc.)
            key: Setting key
            value: New value
            
        Returns:
            True if updated successfully, False otherwise
        """
        try:
            if hasattr(self, category):
                category_dict = getattr(self, category)
                if isinstance(category_dict, dict):
                    category_dict[key] = value
                    return True
            return False
        except Exception:
            return False


# Global configuration instance
config = Config()
