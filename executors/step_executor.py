"""
Step executor for executing individual plan steps.
Implements the execution phase of the Plan & Execute pattern.
"""

import logging
from typing import Dict, Any, Optional
from tools.tool_registry import ToolRegistry


class StepExecutor:
    """
    Executor for individual plan steps with error handling and retry logic.
    """
    
    def __init__(self, max_retries: int = 2):
        """
        Initialize the step executor.
        
        Args:
            max_retries: Maximum number of retry attempts for failed steps
        """
        self.tool_registry = ToolRegistry()
        self.max_retries = max_retries
        self.logger = logging.getLogger("step_executor")
    
    def execute_step(self, step: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute a single plan step.
        
        Args:
            step: Step dictionary with tool and parameters
            context: Execution context with previous results
            
        Returns:
            Step execution result
        """
        step_num = step.get("step_num", 0)
        tool_name = step.get("tool", "")
        params = step.get("params", {})
        description = step.get("description", f"Step {step_num}")
        
        self.logger.info(f"Executing step {step_num}: {description}")
        
        # Enhance parameters with context if available
        enhanced_params = self._enhance_params_with_context(params, context)
        
        # Execute with retry logic
        for attempt in range(self.max_retries + 1):
            try:
                # Execute tool
                result = self.tool_registry.execute_tool(tool_name, **enhanced_params)
                
                # Process result
                processed_result = self._process_step_result(result, step, context)
                
                # Update step status
                step["status"] = "completed" if result.get("success") else "failed"
                step["result"] = processed_result
                step["attempts"] = attempt + 1
                
                self.logger.info(f"Step {step_num} completed successfully")
                return {
                    "success": True,
                    "step": step,
                    "result": processed_result,
                    "error": None
                }
                
            except Exception as e:
                error_msg = f"Step {step_num} failed (attempt {attempt + 1}): {str(e)}"
                self.logger.warning(error_msg)
                
                if attempt < self.max_retries:
                    # Wait before retry
                    import time
                    time.sleep(1)
                    continue
                else:
                    # Final failure
                    step["status"] = "failed"
                    step["error"] = str(e)
                    step["attempts"] = attempt + 1
                    
                    return {
                        "success": False,
                        "step": step,
                        "result": None,
                        "error": error_msg
                    }
    
    def _enhance_params_with_context(self, params: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enhance step parameters with context from previous steps.
        
        Args:
            params: Original parameters
            context: Execution context
            
        Returns:
            Enhanced parameters
        """
        if not context:
            return params
        
        enhanced_params = params.copy()
        
        # Look for parameter placeholders that reference previous results
        for key, value in enhanced_params.items():
            if isinstance(value, str) and "{{" in value and "}}" in value:
                # Replace placeholders with context values
                enhanced_params[key] = self._replace_placeholders(value, context)
        
        return enhanced_params
    
    def _replace_placeholders(self, text: str, context: Dict[str, Any]) -> str:
        """
        Replace placeholders in text with context values.
        
        Args:
            text: Text with placeholders
            context: Context dictionary
            
        Returns:
            Text with replaced placeholders
        """
        import re
        
        def replace_placeholder(match):
            placeholder = match.group(1)
            parts = placeholder.split('.')
            
            # Navigate context dictionary
            value = context
            for part in parts:
                if isinstance(value, dict) and part in value:
                    value = value[part]
                else:
                    return match.group(0)  # Return original if not found
            
            return str(value) if value is not None else ""
        
        # Replace {{step.result.field}} patterns
        return re.sub(r'\{\{([^}]+)\}\}', replace_placeholder, text)
    
    def _process_step_result(self, result: Dict[str, Any], step: Dict[str, Any], 
                           context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process step execution result for context.
        
        Args:
            result: Tool execution result
            step: Step information
            context: Execution context
            
        Returns:
            Processed result
        """
        processed = {
            "step_num": step.get("step_num"),
            "tool": step.get("tool"),
            "success": result.get("success", False),
            "execution_time": result.get("execution_time", 0),
            "timestamp": result.get("timestamp", "")
        }
        
        if result.get("success"):
            # Extract key information from successful results
            tool_result = result.get("result", {})
            
            # Store different types of results
            if isinstance(tool_result, dict):
                # Web search results
                if "results" in tool_result:
                    processed["search_results"] = tool_result["results"]
                    processed["summary"] = f"Found {len(tool_result['results'])} search results"
                
                # Calculator results
                elif "result" in tool_result:
                    processed["calculation"] = tool_result["result"]
                    processed["summary"] = f"Calculated: {tool_result['result']}"
                
                # File operation results
                elif "filename" in tool_result:
                    processed["file_info"] = tool_result
                    processed["summary"] = f"File operation completed: {tool_result.get('filename', 'unknown')}"
                
                # DateTime results
                elif "datetime" in tool_result:
                    processed["datetime_info"] = tool_result
                    processed["summary"] = f"Time information: {tool_result.get('datetime', 'unknown')}"
                
                # Code execution results
                elif "output" in tool_result:
                    processed["code_output"] = tool_result["output"]
                    processed["summary"] = f"Code executed: {tool_result.get('output', 'No output')[:100]}..."
                
                # API call results
                elif "status_code" in tool_result:
                    processed["api_response"] = tool_result
                    processed["summary"] = f"API call completed with status {tool_result.get('status_code', 'unknown')}"
                
                else:
                    processed["raw_result"] = tool_result
                    processed["summary"] = "Tool executed successfully"
            else:
                processed["raw_result"] = tool_result
                processed["summary"] = "Tool executed successfully"
        else:
            processed["error"] = result.get("error", "Unknown error")
            processed["summary"] = f"Tool failed: {processed['error']}"
        
        return processed
    
    def can_execute_step(self, step: Dict[str, Any], context: Dict[str, Any]) -> bool:
        """
        Check if a step can be executed based on dependencies.
        
        Args:
            step: Step to check
            context: Execution context
            
        Returns:
            True if step can be executed, False otherwise
        """
        depends_on = step.get("depends_on", [])
        
        if not depends_on:
            return True
        
        # Check if all dependencies are completed
        for dep_step_num in depends_on:
            dep_key = f"step_{dep_step_num}"
            if dep_key not in context or not context[dep_key].get("success", False):
                return False
        
        return True
    
    def get_step_status(self, step: Dict[str, Any]) -> str:
        """
        Get current status of a step.
        
        Args:
            step: Step dictionary
            
        Returns:
            Step status string
        """
        return step.get("status", "pending")
    
    def get_ready_steps(self, plan: list, context: Dict[str, Any]) -> list:
        """
        Get list of steps that are ready to execute.
        
        Args:
            plan: List of plan steps
            context: Execution context
            
        Returns:
            List of ready steps
        """
        ready_steps = []
        
        for step in plan:
            if (step.get("status") == "pending" and 
                self.can_execute_step(step, context)):
                ready_steps.append(step)
        
        return ready_steps
