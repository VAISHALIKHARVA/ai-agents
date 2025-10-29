"""
Prompt templates for AI Agent system.
Contains all prompt templates for ReAct, Plan & Execute, and tool usage.
"""

from typing import Dict, Any, List


class PromptTemplates:
    """
    Collection of prompt templates for the AI Agent system.
    """
    
    @staticmethod
    def get_react_system_prompt(tool_descriptions: str) -> str:
        """
        Get system prompt for ReAct pattern.
        
        Args:
            tool_descriptions: Formatted tool descriptions
            
        Returns:
            ReAct system prompt
        """
        return f"""You are an AI assistant that uses the ReAct (Reasoning and Acting) pattern to help users.

Available tools:
{tool_descriptions}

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

    @staticmethod
    def get_react_thinking_prompt(user_input: str, conversation_history: List[Dict], 
                                 iteration: int, max_iterations: int) -> str:
        """
        Get thinking prompt for ReAct pattern.
        
        Args:
            user_input: User's input
            conversation_history: Previous conversation steps
            iteration: Current iteration number
            max_iterations: Maximum iterations allowed
            
        Returns:
            Thinking prompt
        """
        prompt = f"""User Query: {user_input}

Current iteration: {iteration + 1}/{max_iterations}

Previous steps:
"""
        
        for i, step in enumerate(conversation_history):
            prompt += f"\nStep {i + 1}:"
            prompt += f"\nThinking: {step.get('thinking', 'No thinking recorded')}"
            if 'tool_call' in step:
                prompt += f"\nTool used: {step['tool_call'].get('tool', 'Unknown')}"
            if 'observation' in step:
                prompt += f"\nResult: {step['observation']}\n"
        
        prompt += f"""

Think step by step:
1. What is the user asking for?
2. Do I need to use any tools to answer this question?
3. If yes, which tool should I use and with what parameters?
4. If no, how can I provide a helpful response directly?

Output your reasoning, and if you need a tool, output the tool call in JSON format:
{{"tool": "tool_name", "params": {{"param1": "value1"}}}}

If no tool is needed, just provide your reasoning and response."""
        
        return prompt

    @staticmethod
    def get_plan_generation_prompt(tool_descriptions: str) -> str:
        """
        Get prompt template for plan generation.
        
        Args:
            tool_descriptions: Formatted tool descriptions
            
        Returns:
            Plan generation prompt
        """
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

    @staticmethod
    def get_synthesis_prompt(user_input: str, execution_results: str) -> str:
        """
        Get prompt template for answer synthesis.
        
        Args:
            user_input: Original user query
            execution_results: Formatted execution results
            
        Returns:
            Synthesis prompt
        """
        return f"""User Query: {user_input}

Execution Results:
{execution_results}

Based on the execution results, provide a comprehensive and helpful answer to the user's query. 
Synthesize the information from all successful steps into a coherent response.

Guidelines:
- Be comprehensive but concise
- Highlight key findings and insights
- If some steps failed, acknowledge limitations
- Provide actionable information when possible
- Use a clear, professional tone"""

    @staticmethod
    def get_tool_selection_prompt(user_input: str, available_tools: List[str]) -> str:
        """
        Get prompt template for tool selection.
        
        Args:
            user_input: User's input
            available_tools: List of available tool names
            
        Returns:
            Tool selection prompt
        """
        tools_list = ", ".join(available_tools)
        
        return f"""User Query: {user_input}

Available tools: {tools_list}

Determine which tool would be most appropriate for this query. Consider:
1. What type of information or action is needed?
2. Which tool can best fulfill this need?
3. What parameters would be required?

Output your reasoning and the tool selection in this format:
Tool: [tool_name]
Reasoning: [why this tool is appropriate]
Parameters: {{"param1": "value1", "param2": "value2"}}"""

    @staticmethod
    def get_error_handling_prompt(error_message: str, context: str) -> str:
        """
        Get prompt template for error handling.
        
        Args:
            error_message: Error that occurred
            context: Context where error occurred
            
        Returns:
            Error handling prompt
        """
        return f"""An error occurred while processing the user's request:

Error: {error_message}
Context: {context}

Provide a helpful response to the user that:
1. Acknowledges the error occurred
2. Explains what went wrong in simple terms
3. Suggests alternative approaches if possible
4. Maintains a helpful and professional tone

Do not expose technical details to the user."""

    @staticmethod
    def get_replanning_prompt(original_query: str, failed_steps: str, 
                             context: str) -> str:
        """
        Get prompt template for replanning after failures.
        
        Args:
            original_query: Original user query
            failed_steps: Description of failed steps
            context: Current execution context
            
        Returns:
            Replanning prompt
        """
        return f"""Original Query: {original_query}

Failed Steps:
{failed_steps}

Current Context:
{context}

The following steps failed. Create alternative steps to achieve the same goals. 
Consider:
1. What alternative approaches could work?
2. Are there different tools that could accomplish the same task?
3. Can we break down the failed step into smaller, simpler steps?
4. What information do we already have that we can build upon?

Output only a JSON array of new steps in the same format as the original plan."""

    @staticmethod
    def get_progress_update_prompt(step_number: int, step_description: str, 
                                 status: str) -> str:
        """
        Get prompt template for progress updates.
        
        Args:
            step_number: Current step number
            step_description: Description of current step
            status: Current status
            
        Returns:
            Progress update prompt
        """
        return f"""Progress Update:
Step {step_number}: {step_description}
Status: {status}

Provide a brief, user-friendly update about the current progress."""

    @staticmethod
    def get_tool_usage_examples() -> Dict[str, List[Dict[str, Any]]]:
        """
        Get examples of tool usage for few-shot learning.
        
        Returns:
            Dictionary of tool usage examples
        """
        return {
            "web_search": [
                {
                    "query": "What's the weather in Paris?",
                    "tool_call": {"tool": "web_search", "params": {"query": "weather Paris today", "num_results": 3}},
                    "expected_result": "Current weather information for Paris"
                },
                {
                    "query": "Find information about Python frameworks",
                    "tool_call": {"tool": "web_search", "params": {"query": "Python web frameworks 2024", "num_results": 5}},
                    "expected_result": "List of Python web frameworks"
                }
            ],
            "calculator": [
                {
                    "query": "Calculate 15% tip on $84.50",
                    "tool_call": {"tool": "calculator", "params": {"expression": "84.50 * 0.15"}},
                    "expected_result": "12.675"
                },
                {
                    "query": "What is 2 to the power of 8?",
                    "tool_call": {"tool": "calculator", "params": {"expression": "2**8"}},
                    "expected_result": "256"
                }
            ],
            "datetime": [
                {
                    "query": "What time is it now?",
                    "tool_call": {"tool": "datetime", "params": {"action": "current"}},
                    "expected_result": "Current date and time"
                },
                {
                    "query": "What time is it in Tokyo?",
                    "tool_call": {"tool": "datetime", "params": {"action": "timezone_convert", "timezone": "Asia/Tokyo"}},
                    "expected_result": "Current time in Tokyo timezone"
                }
            ],
            "file_operations": [
                {
                    "query": "Save this text to a file",
                    "tool_call": {"tool": "file_operations", "params": {"action": "write", "filename": "notes.txt", "content": "User's text here"}},
                    "expected_result": "File saved successfully"
                },
                {
                    "query": "List files in the data directory",
                    "tool_call": {"tool": "file_operations", "params": {"action": "list"}},
                    "expected_result": "List of files in data directory"
                }
            ],
            "code_executor": [
                {
                    "query": "Run this Python code: print('Hello World')",
                    "tool_call": {"tool": "code_executor", "params": {"code": "print('Hello World')"}},
                    "expected_result": "Hello World"
                }
            ],
            "api_caller": [
                {
                    "query": "Make a request to an API",
                    "tool_call": {"tool": "api_caller", "params": {"url": "https://api.example.com/data", "method": "GET"}},
                    "expected_result": "API response data"
                }
            ]
        }

    @staticmethod
    def get_conversation_context_prompt(conversation_history: List[Dict]) -> str:
        """
        Get prompt template for conversation context.
        
        Args:
            conversation_history: Previous conversation steps
            
        Returns:
            Conversation context prompt
        """
        if not conversation_history:
            return "No previous conversation context."
        
        context = "Previous conversation:\n"
        for i, step in enumerate(conversation_history[-3:]):  # Last 3 steps
            context += f"Step {i + 1}:\n"
            context += f"User: {step.get('user', 'Unknown')}\n"
            context += f"Agent: {step.get('agent', 'No response')}\n"
            if 'thinking' in step:
                context += f"Thinking: {step['thinking'][:200]}...\n"
            context += "\n"
        
        return context

    @staticmethod
    def get_final_response_prompt(user_input: str, tool_results: List[Dict]) -> str:
        """
        Get prompt template for final response generation.
        
        Args:
            user_input: Original user input
            tool_results: Results from tool executions
            
        Returns:
            Final response prompt
        """
        prompt = f"""User Query: {user_input}

Tool Results:
"""
        
        for i, result in enumerate(tool_results):
            prompt += f"Result {i + 1}:\n"
            prompt += f"Tool: {result.get('tool', 'Unknown')}\n"
            prompt += f"Success: {result.get('success', False)}\n"
            if result.get('success'):
                prompt += f"Data: {str(result.get('result', {}))[:200]}...\n"
            else:
                prompt += f"Error: {result.get('error', 'Unknown error')}\n"
            prompt += "\n"
        
        prompt += """
Based on the tool results above, provide a comprehensive and helpful response to the user's query. 
Synthesize the information from successful tool executions into a coherent answer."""
        
        return prompt
