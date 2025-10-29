"""
Code executor tool for safe Python code execution.
Provides code execution capabilities for the AI Agent with security restrictions.
"""

import io
import sys
import signal
import time
import logging
from typing import Dict, Any, Optional
from tools.base_tool import BaseTool


class CodeExecutorTool(BaseTool):
    """
    Tool for safely executing Python code with restrictions.
    """
    
    def __init__(self, timeout: int = 5, max_memory: int = 50 * 1024 * 1024):  # 50MB
        """
        Initialize the code executor tool.
        
        Args:
            timeout: Maximum execution time in seconds
            max_memory: Maximum memory usage in bytes
        """
        super().__init__(
            name="code_executor",
            description="Execute Python code safely with timeout and resource limits",
            parameters={
                "code": {
                    "type": "string",
                    "description": "Python code to execute",
                    "required": True
                },
                "timeout": {
                    "type": "integer",
                    "description": "Execution timeout in seconds (default: 5)",
                    "required": False,
                    "default": 5
                }
            }
        )
        
        self.default_timeout = timeout
        self.max_memory = max_memory
        
        # Blocked modules and functions
        self.blocked_modules = {
            'os', 'sys', 'subprocess', 'importlib', 'importlib.util',
            'shutil', 'glob', 'pathlib', 'tempfile', 'zipfile',
            'socket', 'urllib', 'http', 'ftplib', 'smtplib',
            'pickle', 'marshal', 'shelve', 'dbm', 'sqlite3',
            'multiprocessing', 'threading', 'concurrent',
            'ctypes', 'cffi', 'cProfile', 'pstats'
        }
        
        # Blocked built-in functions
        self.blocked_builtins = {
            'eval', 'exec', 'compile', 'open', 'input', 'raw_input',
            '__import__', 'reload', 'vars', 'dir', 'globals', 'locals',
            'getattr', 'setattr', 'delattr', 'hasattr'
        }
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute Python code safely.
        
        Args:
            code: Python code to execute
            timeout: Execution timeout in seconds
            
        Returns:
            Dictionary with execution result
        """
        code = kwargs.get("code", "")
        timeout = min(kwargs.get("timeout", self.default_timeout), 10)  # Max 10 seconds
        
        if not code.strip():
            return {
                "success": False,
                "result": None,
                "error": "Code cannot be empty"
            }
        
        # Validate code for security
        validation_result = self._validate_code(code)
        if not validation_result["valid"]:
            return {
                "success": False,
                "result": None,
                "error": f"Code validation failed: {validation_result['error']}"
            }
        
        try:
            # Execute code with timeout
            result = self._execute_with_timeout(code, timeout)
            
            return {
                "success": True,
                "result": {
                    "output": result["output"],
                    "error": result["error"],
                    "execution_time": result["execution_time"],
                    "code": code
                },
                "error": None
            }
            
        except Exception as e:
            return {
                "success": False,
                "result": None,
                "error": f"Code execution failed: {str(e)}"
            }
    
    def _validate_code(self, code: str) -> Dict[str, Any]:
        """
        Validate code for security issues.
        
        Args:
            code: Code to validate
            
        Returns:
            Validation result
        """
        import ast
        
        try:
            # Parse code into AST
            tree = ast.parse(code)
            
            # Check for dangerous patterns
            for node in ast.walk(tree):
                # Check for imports
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name in self.blocked_modules:
                            return {
                                "valid": False,
                                "error": f"Blocked module: {alias.name}"
                            }
                
                elif isinstance(node, ast.ImportFrom):
                    if node.module in self.blocked_modules:
                        return {
                            "valid": False,
                            "error": f"Blocked module: {node.module}"
                        }
                
                # Check for function calls
                elif isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name):
                        if node.func.id in self.blocked_builtins:
                            return {
                                "valid": False,
                                "error": f"Blocked function: {node.func.id}"
                            }
                
                # Check for attribute access
                elif isinstance(node, ast.Attribute):
                    if isinstance(node.value, ast.Name) and node.value.id == '__builtins__':
                        return {
                            "valid": False,
                            "error": "Access to __builtins__ is not allowed"
                        }
            
            return {"valid": True, "error": None}
            
        except SyntaxError as e:
            return {
                "valid": False,
                "error": f"Syntax error: {str(e)}"
            }
        except Exception as e:
            return {
                "valid": False,
                "error": f"Validation error: {str(e)}"
            }
    
    def _execute_with_timeout(self, code: str, timeout: int) -> Dict[str, Any]:
        """
        Execute code with timeout protection.
        
        Args:
            code: Code to execute
            timeout: Timeout in seconds
            
        Returns:
            Execution result
        """
        # Capture stdout and stderr
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        
        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()
        
        start_time = time.time()
        
        try:
            # Redirect stdout and stderr
            sys.stdout = stdout_capture
            sys.stderr = stderr_capture
            
            # Create restricted execution environment
            safe_globals = self._create_safe_environment()
            safe_locals = {}
            
            # Set up timeout
            def timeout_handler(signum, frame):
                raise TimeoutError("Code execution timed out")
            
            # Execute code
            if hasattr(signal, 'SIGALRM'):  # Unix systems
                signal.signal(signal.SIGALRM, timeout_handler)
                signal.alarm(timeout)
            
            try:
                exec(code, safe_globals, safe_locals)
            finally:
                if hasattr(signal, 'SIGALRM'):
                    signal.alarm(0)  # Cancel alarm
            
            execution_time = time.time() - start_time
            
            # Get captured output
            output = stdout_capture.getvalue()
            error = stderr_capture.getvalue()
            
            return {
                "output": output,
                "error": error,
                "execution_time": execution_time
            }
            
        except TimeoutError:
            return {
                "output": "",
                "error": f"Code execution timed out after {timeout} seconds",
                "execution_time": time.time() - start_time
            }
        except Exception as e:
            return {
                "output": stdout_capture.getvalue(),
                "error": f"Execution error: {str(e)}",
                "execution_time": time.time() - start_time
            }
        finally:
            # Restore stdout and stderr
            sys.stdout = old_stdout
            sys.stderr = old_stderr
    
    def _create_safe_environment(self) -> Dict[str, Any]:
        """
        Create a safe execution environment.
        
        Returns:
            Dictionary with safe globals
        """
        import math
        import random
        import datetime
        import json
        import re
        
        # Safe built-ins
        safe_builtins = {
            'abs', 'all', 'any', 'bin', 'bool', 'chr', 'dict', 'enumerate',
            'filter', 'float', 'format', 'frozenset', 'hex', 'int', 'isinstance',
            'issubclass', 'iter', 'len', 'list', 'map', 'max', 'min', 'oct',
            'ord', 'pow', 'print', 'range', 'repr', 'reversed', 'round',
            'set', 'slice', 'sorted', 'str', 'sum', 'tuple', 'type', 'zip'
        }
        
        # Create restricted builtins
        restricted_builtins = {}
        for name in safe_builtins:
            if name in __builtins__:
                restricted_builtins[name] = __builtins__[name]
        
        # Add safe modules
        safe_globals = {
            '__builtins__': restricted_builtins,
            'math': math,
            'random': random,
            'datetime': datetime,
            'json': json,
            're': re,
            'time': time,
            'logging': logging
        }
        
        return safe_globals
    
    def validate_input(self, **kwargs) -> bool:
        """
        Validate code executor input parameters.
        
        Args:
            **kwargs: Parameters to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not super().validate_input(**kwargs):
            return False
        
        code = kwargs.get("code", "")
        if not isinstance(code, str) or len(code.strip()) < 1:
            self.logger.warning("Code must be a non-empty string")
            return False
        
        timeout = kwargs.get("timeout", self.default_timeout)
        if not isinstance(timeout, int) or timeout < 1 or timeout > 10:
            self.logger.warning("Timeout must be an integer between 1 and 10 seconds")
            return False
        
        # Check for obviously dangerous patterns
        dangerous_patterns = [
            'import os', 'import sys', 'import subprocess',
            'exec(', 'eval(', '__import__', 'open(',
            'file(', 'input(', 'raw_input('
        ]
        
        code_lower = code.lower()
        for pattern in dangerous_patterns:
            if pattern in code_lower:
                self.logger.warning(f"Potentially dangerous pattern detected: {pattern}")
                return False
        
        return True
