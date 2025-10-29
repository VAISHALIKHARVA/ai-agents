"""
Task planner for breaking down complex queries into executable steps.
Implements the planning phase of the Plan & Execute pattern.
"""

import json
import re
import logging
from typing import Dict, Any, List, Optional
import google.generativeai as genai
from tools.tool_registry import ToolRegistry


class TaskPlanner:
    """
    Task planner that breaks down complex queries into executable steps.
    """
    
    def __init__(self, model_name: str = 'gemini-2.0-flash'):
        """
        Initialize the task planner.
        
        Args:
            model_name: Name of the Gemini model to use
        """
        self.model = genai.GenerativeModel(model_name)
        self.tool_registry = ToolRegistry()
        self.logger = logging.getLogger("task_planner")
        
        # Planning prompt template
        self.planning_prompt = self._create_planning_prompt()
    
    def create_plan(self, query: str) -> List[Dict[str, Any]]:
        """
        Create an execution plan for the given query.
        
        Args:
            query: User query to plan for
            
        Returns:
            List of plan steps
        """
        try:
            # Generate plan using LLM
            plan_prompt = self._create_plan_prompt(query)
            response = self.model.generate_content(plan_prompt)
            
            if not response or not response.text:
                return self._create_fallback_plan(query)
            
            # Parse plan from LLM response
            plan = self._parse_plan(response.text)
            
            # Validate and enhance plan
            validated_plan = self._validate_plan(plan, query)
            
            self.logger.info(f"Created plan with {len(validated_plan)} steps for query: {query}")
            return validated_plan
            
        except Exception as e:
            self.logger.error(f"Error creating plan: {str(e)}")
            return self._create_fallback_plan(query)
    
    def _create_planning_prompt(self) -> str:
        """
        Create the base planning prompt template.
        
        Returns:
            Planning prompt string
        """
        tool_descriptions = self.tool_registry.get_tool_descriptions()
        
        return f"""You are a task planner that breaks down complex user queries into executable steps.

Available tools:
{tool_descriptions}

When creating a plan, follow these guidelines:
1. Break down the query into logical, sequential steps
2. Each step should use one of the available tools
3. Steps should build upon each other when possible
4. Include parameter estimates for each tool call
5. Consider dependencies between steps
6. Keep steps focused and specific

Output format for each step:
{{
    "step_num": 1,
    "description": "Clear description of what this step does",
    "tool": "tool_name",
    "params": {{"param1": "value1", "param2": "value2"}},
    "depends_on": []  // List of step numbers this step depends on
}}

Example plan for "Research Python web frameworks and save findings":
[
    {{
        "step_num": 1,
        "description": "Search for top Python web frameworks",
        "tool": "web_search",
        "params": {{"query": "top Python web frameworks 2024", "num_results": 5}},
        "depends_on": []
    }},
    {{
        "step_num": 2,
        "description": "Extract and organize framework information",
        "tool": "code_executor",
        "params": {{"code": "# Process search results and extract key information"}},
        "depends_on": [1]
    }},
    {{
        "step_num": 3,
        "description": "Save findings to file",
        "tool": "file_operations",
        "params": {{"action": "write", "filename": "frameworks.txt", "content": "Findings here"}},
        "depends_on": [2]
    }}
]"""
    
    def _create_plan_prompt(self, query: str) -> str:
        """
        Create specific planning prompt for a query.
        
        Args:
            query: User query to plan for
            
        Returns:
            Planning prompt string
        """
        return f"""{self.planning_prompt}

User Query: {query}

Create a detailed execution plan for this query. Output only the JSON array of steps, no additional text."""
    
    def _parse_plan(self, response_text: str) -> List[Dict[str, Any]]:
        """
        Parse plan from LLM response.
        
        Args:
            response_text: Raw response text from LLM
            
        Returns:
            Parsed plan steps
        """
        try:
            # Try to find JSON array in the response
            json_pattern = r'\[.*?\]'
            matches = re.findall(json_pattern, response_text, re.DOTALL)
            
            for match in matches:
                try:
                    plan = json.loads(match)
                    if isinstance(plan, list) and len(plan) > 0:
                        return plan
                except json.JSONDecodeError:
                    continue
            
            # If no JSON found, try to parse the entire response
            plan = json.loads(response_text)
            if isinstance(plan, list):
                return plan
            
            return []
            
        except json.JSONDecodeError:
            self.logger.warning("Could not parse plan from LLM response")
            return []
    
    def _validate_plan(self, plan: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        """
        Validate and enhance plan steps.
        
        Args:
            plan: Raw plan steps
            query: Original query
            
        Returns:
            Validated plan steps
        """
        if not plan:
            return self._create_fallback_plan(query)
        
        validated_plan = []
        available_tools = self.tool_registry.get_available_tools()
        
        for i, step in enumerate(plan):
            # Ensure required fields
            validated_step = {
                "step_num": step.get("step_num", i + 1),
                "description": step.get("description", f"Step {i + 1}"),
                "tool": step.get("tool", ""),
                "params": step.get("params", {}),
                "depends_on": step.get("depends_on", []),
                "status": "pending"
            }
            
            # Validate tool exists
            if validated_step["tool"] not in available_tools:
                # Try to find a suitable alternative
                alternative_tool = self._find_alternative_tool(validated_step["tool"], available_tools)
                if alternative_tool:
                    validated_step["tool"] = alternative_tool
                    validated_step["description"] += f" (using {alternative_tool} instead)"
                else:
                    self.logger.warning(f"Tool {validated_step['tool']} not available, skipping step")
                    continue
            
            # Validate dependencies
            if validated_step["depends_on"]:
                max_dep = max(validated_step["depends_on"])
                if max_dep >= validated_step["step_num"]:
                    validated_step["depends_on"] = []
            
            validated_plan.append(validated_step)
        
        return validated_plan
    
    def _find_alternative_tool(self, requested_tool: str, available_tools: List[str]) -> Optional[str]:
        """
        Find alternative tool for unavailable tool.
        
        Args:
            requested_tool: Requested tool name
            available_tools: List of available tools
            
        Returns:
            Alternative tool name or None
        """
        # Simple mapping of alternatives
        alternatives = {
            "search": "web_search",
            "calculate": "calculator",
            "time": "datetime",
            "file": "file_operations",
            "code": "code_executor",
            "api": "api_caller"
        }
        
        for key, alt_tool in alternatives.items():
            if key in requested_tool.lower() and alt_tool in available_tools:
                return alt_tool
        
        return None
    
    def _create_fallback_plan(self, query: str) -> List[Dict[str, Any]]:
        """
        Create a simple fallback plan when LLM planning fails.
        
        Args:
            query: User query
            
        Returns:
            Simple fallback plan
        """
        # Simple heuristic-based planning
        query_lower = query.lower()
        
        if any(word in query_lower for word in ["search", "find", "look up", "research"]):
            return [{
                "step_num": 1,
                "description": "Search for information",
                "tool": "web_search",
                "params": {"query": query, "num_results": 5},
                "depends_on": [],
                "status": "pending"
            }]
        elif any(word in query_lower for word in ["calculate", "compute", "math"]):
            return [{
                "step_num": 1,
                "description": "Perform calculation",
                "tool": "calculator",
                "params": {"expression": query},
                "depends_on": [],
                "status": "pending"
            }]
        elif any(word in query_lower for word in ["time", "date", "when"]):
            return [{
                "step_num": 1,
                "description": "Get current time information",
                "tool": "datetime",
                "params": {"action": "current"},
                "depends_on": [],
                "status": "pending"
            }]
        else:
            # Default to web search
            return [{
                "step_num": 1,
                "description": "Search for information",
                "tool": "web_search",
                "params": {"query": query, "num_results": 3},
                "depends_on": [],
                "status": "pending"
            }]
    
    def get_plan_summary(self, plan: List[Dict[str, Any]]) -> str:
        """
        Get a human-readable summary of the plan.
        
        Args:
            plan: Plan steps
            
        Returns:
            Plan summary string
        """
        if not plan:
            return "No plan available."
        
        summary = f"Execution Plan ({len(plan)} steps):\n\n"
        
        for step in plan:
            summary += f"Step {step['step_num']}: {step['description']}\n"
            summary += f"  Tool: {step['tool']}\n"
            if step.get('depends_on'):
                summary += f"  Depends on: {step['depends_on']}\n"
            summary += "\n"
        
        return summary.strip()
