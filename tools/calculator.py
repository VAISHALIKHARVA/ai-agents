"""
Calculator tool for safe mathematical operations.
Provides mathematical calculation capabilities for the AI Agent.
"""

import ast
import math
import re
import logging
from typing import Dict, Any, Union
from tools.base_tool import BaseTool


class CalculatorTool(BaseTool):
    """
    Tool for performing mathematical calculations safely.
    """
    
    def __init__(self):
        """
        Initialize the calculator tool.
        """
        super().__init__(
            name="calculator",
            description="Perform mathematical calculations safely",
            parameters={
                "expression": {
                    "type": "string",
                    "description": "Mathematical expression to evaluate (e.g., '2 + 3 * 4')",
                    "required": True
                },
                "precision": {
                    "type": "integer",
                    "description": "Number of decimal places for result (default: 2)",
                    "required": False,
                    "default": 2
                }
            }
        )
        
        # Allowed functions and constants
        self.allowed_names = {
            # Basic math functions
            'abs': abs, 'round': round, 'min': min, 'max': max,
            'sum': sum, 'pow': pow,
            # Math module functions
            'sqrt': math.sqrt, 'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
            'asin': math.asin, 'acos': math.acos, 'atan': math.atan,
            'sinh': math.sinh, 'cosh': math.cosh, 'tanh': math.tanh,
            'log': math.log, 'log10': math.log10, 'log2': math.log2,
            'exp': math.exp, 'ceil': math.ceil, 'floor': math.floor,
            'factorial': math.factorial, 'gcd': math.gcd,
            # Constants
            'pi': math.pi, 'e': math.e, 'tau': math.tau,
            'inf': math.inf, 'nan': math.nan
        }
    
    def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute mathematical calculation.
        
        Args:
            expression: Mathematical expression to evaluate
            precision: Number of decimal places for result
            
        Returns:
            Dictionary with calculation result
        """
        expression = kwargs.get("expression", "")
        precision = kwargs.get("precision", 2)
        
        if not expression.strip():
            return {
                "success": False,
                "result": None,
                "error": "Expression cannot be empty"
            }
        
        try:
            # Clean and validate expression
            cleaned_expr = self._clean_expression(expression)
            
            # Create safe evaluation environment
            safe_env = self._create_safe_environment()
            
            # Parse and evaluate expression
            tree = ast.parse(cleaned_expr, mode='eval')
            result = self._safe_eval(tree.body, safe_env)
            
            # Format result with specified precision
            if isinstance(result, (int, float)):
                if isinstance(result, float):
                    formatted_result = round(result, precision)
                else:
                    formatted_result = result
            else:
                formatted_result = result
            
            return {
                "success": True,
                "result": {
                    "expression": expression,
                    "result": formatted_result,
                    "formatted": f"{formatted_result:.{precision}f}" if isinstance(formatted_result, float) else str(formatted_result)
                },
                "error": None
            }
            
        except Exception as e:
            return {
                "success": False,
                "result": None,
                "error": f"Calculation failed: {str(e)}"
            }
    
    def _clean_expression(self, expression: str) -> str:
        """
        Clean and sanitize mathematical expression.
        
        Args:
            expression: Raw expression string
            
        Returns:
            Cleaned expression string
        """
        # Remove whitespace
        cleaned = expression.strip()
        
        # Replace common mathematical symbols
        replacements = {
            '×': '*',
            '÷': '/',
            '^': '**',
            '²': '**2',
            '³': '**3',
            '√': 'sqrt',
            'π': 'pi',
            '∞': 'inf'
        }
        
        for old, new in replacements.items():
            cleaned = cleaned.replace(old, new)
        
        return cleaned
    
    def _create_safe_environment(self) -> Dict[str, Any]:
        """
        Create a safe evaluation environment with allowed functions.
        
        Returns:
            Dictionary with safe functions and constants
        """
        return self.allowed_names.copy()
    
    def _safe_eval(self, node: ast.AST, env: Dict[str, Any]) -> Any:
        """
        Safely evaluate AST node.
        
        Args:
            node: AST node to evaluate
            env: Environment with allowed names
            
        Returns:
            Evaluation result
        """
        if isinstance(node, ast.Expression):
            return self._safe_eval(node.body, env)
        
        elif isinstance(node, ast.Constant):
            return node.value
        
        elif isinstance(node, ast.Name):
            if node.id in env:
                return env[node.id]
            else:
                raise NameError(f"Name '{node.id}' is not allowed")
        
        elif isinstance(node, ast.BinOp):
            left = self._safe_eval(node.left, env)
            right = self._safe_eval(node.right, env)
            
            if isinstance(node.op, ast.Add):
                return left + right
            elif isinstance(node.op, ast.Sub):
                return left - right
            elif isinstance(node.op, ast.Mult):
                return left * right
            elif isinstance(node.op, ast.Div):
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                return left / right
            elif isinstance(node.op, ast.FloorDiv):
                if right == 0:
                    raise ZeroDivisionError("Division by zero")
                return left // right
            elif isinstance(node.op, ast.Mod):
                if right == 0:
                    raise ZeroDivisionError("Modulo by zero")
                return left % right
            elif isinstance(node.op, ast.Pow):
                return left ** right
            else:
                raise ValueError(f"Unsupported binary operation: {type(node.op)}")
        
        elif isinstance(node, ast.UnaryOp):
            operand = self._safe_eval(node.operand, env)
            
            if isinstance(node.op, ast.UAdd):
                return +operand
            elif isinstance(node.op, ast.USub):
                return -operand
            else:
                raise ValueError(f"Unsupported unary operation: {type(node.op)}")
        
        elif isinstance(node, ast.Call):
            func = self._safe_eval(node.func, env)
            args = [self._safe_eval(arg, env) for arg in node.args]
            return func(*args)
        
        else:
            raise ValueError(f"Unsupported node type: {type(node)}")
    
    def validate_input(self, **kwargs) -> bool:
        """
        Validate calculator input parameters.
        
        Args:
            **kwargs: Parameters to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not super().validate_input(**kwargs):
            return False
        
        expression = kwargs.get("expression", "")
        if not isinstance(expression, str) or len(expression.strip()) < 1:
            self.logger.warning("Expression must be a non-empty string")
            return False
        
        precision = kwargs.get("precision", 2)
        if not isinstance(precision, int) or precision < 0 or precision > 10:
            self.logger.warning("Precision must be an integer between 0 and 10")
            return False
        
        # Check for potentially dangerous patterns
        dangerous_patterns = [
            r'import\s+',  # Import statements
            r'__\w+__',    # Dunder methods
            r'exec\s*\(',  # Exec calls
            r'eval\s*\(',  # Eval calls
            r'open\s*\(',  # File operations
        ]
        
        for pattern in dangerous_patterns:
            if re.search(pattern, expression, re.IGNORECASE):
                self.logger.warning(f"Potentially dangerous pattern detected: {pattern}")
                return False
        
        return True
