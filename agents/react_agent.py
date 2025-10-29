"""
Enhanced ReAct Agent with tool integration.
Implements the ReAct (Reasoning and Acting) pattern with tool usage.
"""

import json
import re
import logging
from typing import Dict, Any, List, Optional
import google.generativeai as genai
from tools.tool_registry import ToolRegistry


class ReactAgent:
    """
    Enhanced ReAct Agent with tool integration and multi-tool orchestration.
    """
    
    def __init__(self, model_name: str = 'gemini-2.0-flash', max_iterations: int = 5):
        """
        Initialize the ReAct Agent.
        
        Args:
            model_name: Name of the Gemini model to use
            max_iterations: Maximum number of ReAct iterations
        """
        self.model = genai.GenerativeModel(model_name)
        self.tool_registry = ToolRegistry()
        self.max_iterations = max_iterations
        self.logger = logging.getLogger("react_agent")
        
        # System prompt for ReAct pattern
        self.system_prompt = self._create_system_prompt()
    
    def chat(self, user_input: str) -> Dict[str, Any]:
        """
        Process user input using ReAct pattern with tools.
        
        Args:
            user_input: User's input message
            
        Returns:
            Dictionary with agent response and thinking process
        """
        try:
            # Initialize conversation state
            conversation_history = []
            final_response = ""
            thinking_steps = []
            
            # ReAct loop
            for iteration in range(self.max_iterations):
                self.logger.info(f"ReAct iteration {iteration + 1}/{self.max_iterations}")
                
                # THINK: Analyze current state and decide on action
                thinking_prompt = self._create_thinking_prompt(
                    user_input, conversation_history, iteration
                )
                
                thinking_response = self.model.generate_content(thinking_prompt)
                thinking = thinking_response.text if thinking_response else "Unable to generate thinking."
                
                thinking_steps.append({
                    "iteration": iteration + 1,
                    "thinking": thinking
                })
                
                # Extract tool call from thinking
                tool_call = self._extract_tool_call(thinking)
                
                if tool_call:
                    # ACTION: Execute tool
                    tool_result = self._execute_tool_call(tool_call)
                    
                    # OBSERVE: Process tool result
                    observation = self._process_tool_result(tool_result)
                    
                    # Add to conversation history
                    conversation_history.append({
                        "thinking": thinking,
                        "tool_call": tool_call,
                        "tool_result": tool_result,
                        "observation": observation
                    })
                    
                    # Check if we should continue or provide final answer
                    if self._should_continue(thinking, tool_result):
                        continue
                    else:
                        # Generate final response
                        final_response = self._generate_final_response(
                            user_input, conversation_history
                        )
                        break
                else:
                    # No tool call needed, generate direct response
                    final_response = self._generate_direct_response(
                        user_input, thinking
                    )
                    break
            
            # If max iterations reached without final response
            if not final_response:
                final_response = self._generate_final_response(
                    user_input, conversation_history
                )
            
            return {
                "thinking": self._format_thinking_steps(thinking_steps),
                "response": final_response,
                "tool_usage": len(conversation_history),
                "iterations": len(thinking_steps)
            }
            
        except Exception as e:
            self.logger.error(f"ReAct agent error: {str(e)}")
            return {
                "thinking": f"Error in ReAct process: {str(e)}",
                "response": f"Sorry, I encountered an error: {str(e)}. Please try again.",
                "tool_usage": 0,
                "iterations": 0
            }
    
    def _create_system_prompt(self) -> str:
        """
        Create system prompt for ReAct pattern.
        
        Returns:
            System prompt string
        """
        tool_descriptions = self.tool_registry.get_tool_descriptions()
        
        available_tools = self.tool_registry.get_available_tools()
        
        return f"""You are an AI assistant that uses the ReAct (Reasoning and Acting) pattern to help users.

Available tools: {', '.join(available_tools)}

Tool descriptions:
- web_search: Search the web for information (params: query, num_results)
- calculator: Perform mathematical calculations (params: expression, precision)
- datetime: Get current time or convert timezones (params: action, timezone)
- file_operations: Read/write files safely (params: action, filename, content)
- code_executor: Execute Python code safely (params: code, timeout)
- api_caller: Make HTTP requests (params: url, method, headers, data)

ReAct Pattern:
1. THINK: Analyze the user's request and determine what action to take
2. ACTION: If a tool is needed, output a JSON tool call in this format:
   {{"tool": "tool_name", "params": {{"param1": "value1", "param2": "value2"}}}}
3. OBSERVE: Process the tool result and decide if more actions are needed
4. REASON: Determine if you have enough information to provide a final answer

Guidelines:
- Always think step by step
- Use tools when you need real-time information, calculations, or file operations
- If no tool is needed, provide a direct response
- Be helpful, accurate, and concise
- If a tool fails, try an alternative approach or explain the limitation
- Maximum 5 iterations to prevent infinite loops

Tool Call Format:
When you need to use a tool, output ONLY a JSON object like this:
{{"tool": "web_search", "params": {{"query": "Python web frameworks", "num_results": 5}}}}

Do not include any other text with the tool call."""
    
    def _create_thinking_prompt(self, user_input: str, conversation_history: List[Dict], 
                               iteration: int) -> str:
        """
        Create thinking prompt for current iteration.
        
        Args:
            user_input: Original user input
            conversation_history: Previous conversation steps
            iteration: Current iteration number
            
        Returns:
            Thinking prompt string
        """
        prompt = f"""User Query: {user_input}

Current iteration: {iteration + 1}/{self.max_iterations}

Previous steps:
"""
        
        for i, step in enumerate(conversation_history):
            prompt += f"\nStep {i + 1}:"
            prompt += f"\nThinking: {step['thinking']}"
            prompt += f"\nTool used: {step['tool_call']['tool']}"
            prompt += f"\nResult: {step['observation']}\n"
        
        prompt += f"""

Think step by step:
1. What is the user asking for?
2. Do I need to use any tools to answer this question?
3. If yes, which tool should I use and with what parameters?

Available tools: {', '.join(self.tool_registry.get_available_tools())}

For time-related questions, use: {{"tool": "datetime", "params": {{"action": "current", "timezone": "US/Eastern"}}}}
For calculations, use: {{"tool": "calculator", "params": {{"expression": "2+2"}}}}
For web search, use: {{"tool": "web_search", "params": {{"query": "search term", "num_results": 5}}}}

Output your reasoning, and if you need a tool, output ONLY the tool call in JSON format:
{{"tool": "tool_name", "params": {{"param1": "value1"}}}}

If no tool is needed, just provide your reasoning and response."""
        
        return prompt
    
    def _extract_tool_call(self, thinking: str) -> Optional[Dict[str, Any]]:
        """
        Extract tool call from thinking text.
        
        Args:
            thinking: Thinking text from LLM
            
        Returns:
            Tool call dictionary or None
        """
        # Look for JSON tool call in the text
        json_pattern = r'\{[^{}]*"tool"[^{}]*\}'
        matches = re.findall(json_pattern, thinking, re.DOTALL)
        
        for match in matches:
            try:
                tool_call = json.loads(match)
                if "tool" in tool_call and "params" in tool_call:
                    # Validate that the tool exists
                    if self.tool_registry.is_tool_available(tool_call["tool"]):
                        return tool_call
                    else:
                        self.logger.warning(f"Tool {tool_call['tool']} not available")
            except json.JSONDecodeError:
                continue
        
        # Also try to extract from code blocks
        code_block_pattern = r'```.*?(\{[^{}]*"tool"[^{}]*\}).*?```'
        code_matches = re.findall(code_block_pattern, thinking, re.DOTALL)
        
        for match in code_matches:
            try:
                tool_call = json.loads(match)
                if "tool" in tool_call and "params" in tool_call:
                    if self.tool_registry.is_tool_available(tool_call["tool"]):
                        return tool_call
            except json.JSONDecodeError:
                continue
        
        return None
    
    def _execute_tool_call(self, tool_call: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute tool call.
        
        Args:
            tool_call: Tool call dictionary
            
        Returns:
            Tool execution result
        """
        tool_name = tool_call.get("tool")
        params = tool_call.get("params", {})
        
        if not tool_name:
            return {
                "success": False,
                "result": None,
                "error": "Tool name not specified"
            }
        
        return self.tool_registry.execute_tool(tool_name, **params)
    
    def _process_tool_result(self, tool_result: Dict[str, Any]) -> str:
        """
        Process tool result into observation text.
        
        Args:
            tool_result: Tool execution result
            
        Returns:
            Formatted observation text
        """
        if tool_result.get("success"):
            result = tool_result.get("result", {})
            if isinstance(result, dict):
                # Format key information
                key_info = []
                for key, value in result.items():
                    if key in ["title", "link", "snippet", "result", "output", "content"]:
                        key_info.append(f"{key}: {value}")
                
                if key_info:
                    return "; ".join(key_info[:3])  # Limit to 3 key items
                else:
                    return str(result)
            else:
                return str(result)
        else:
            return f"Tool failed: {tool_result.get('error', 'Unknown error')}"
    
    def _should_continue(self, thinking: str, tool_result: Dict[str, Any]) -> bool:
        """
        Determine if ReAct loop should continue.
        
        Args:
            thinking: Current thinking text
            tool_result: Last tool execution result
            
        Returns:
            True if should continue, False otherwise
        """
        # Continue if tool failed and we might try another approach
        if not tool_result.get("success"):
            return True
        
        # Continue if thinking suggests more actions needed
        continue_indicators = [
            "need more information", "should also", "let me also",
            "additionally", "further", "next step"
        ]
        
        thinking_lower = thinking.lower()
        for indicator in continue_indicators:
            if indicator in thinking_lower:
                return True
        
        return False
    
    def _generate_final_response(self, user_input: str, conversation_history: List[Dict]) -> str:
        """
        Generate final response based on conversation history.
        
        Args:
            user_input: Original user input
            conversation_history: All conversation steps
            
        Returns:
            Final response string
        """
        if not conversation_history:
            return "I'm not sure how to help with that. Could you please rephrase your question?"
        
        # Create synthesis prompt
        synthesis_prompt = f"""User Query: {user_input}

Based on the following tool usage and results, provide a comprehensive and helpful response:

"""
        
        for i, step in enumerate(conversation_history):
            synthesis_prompt += f"\nStep {i + 1}:"
            synthesis_prompt += f"\nTool: {step['tool_call']['tool']}"
            synthesis_prompt += f"\nParameters: {step['tool_call']['params']}"
            synthesis_prompt += f"\nResult: {step['observation']}\n"
        
        synthesis_prompt += "\nProvide a clear, helpful response to the user's question based on the information gathered."
        
        try:
            response = self.model.generate_content(synthesis_prompt)
            return response.text if response else "I gathered some information but couldn't generate a proper response."
        except Exception as e:
            self.logger.error(f"Error generating final response: {e}")
            return "I encountered an error while generating the final response."
    
    def _generate_direct_response(self, user_input: str, thinking: str) -> str:
        """
        Generate direct response without tools.
        
        Args:
            user_input: User input
            thinking: Thinking text
            
        Returns:
            Direct response string
        """
        prompt = f"""User Query: {user_input}

Based on your knowledge, provide a helpful and accurate response to the user's question.

Your thinking: {thinking}

Provide a clear, helpful response:"""
        
        try:
            response = self.model.generate_content(prompt)
            return response.text if response else "I'm not sure how to help with that."
        except Exception as e:
            self.logger.error(f"Error generating direct response: {e}")
            return "I encountered an error while generating a response."
    
    def _format_thinking_steps(self, thinking_steps: List[Dict]) -> str:
        """
        Format thinking steps for display.
        
        Args:
            thinking_steps: List of thinking step dictionaries
            
        Returns:
            Formatted thinking text
        """
        if not thinking_steps:
            return "No thinking steps recorded."
        
        formatted = "ReAct Thinking Process:\n\n"
        
        for step in thinking_steps:
            formatted += f"Step {step['iteration']}:\n"
            formatted += f"{step['thinking']}\n\n"
        
        return formatted.strip()
