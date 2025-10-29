"""
Plan & Execute Agent for complex task handling.
Implements the Plan & Execute pattern with task decomposition and step-by-step execution.
"""

import logging
from typing import Dict, Any, List, Optional, Callable
import google.generativeai as genai
from planners.task_planner import TaskPlanner
from executors.step_executor import StepExecutor


class PlanExecuteAgent:
    """
    Plan & Execute Agent that breaks down complex tasks into steps and executes them.
    """
    
    def __init__(self, model_name: str = 'gemini-2.0-flash', max_replan_attempts: int = 1):
        """
        Initialize the Plan & Execute Agent.
        
        Args:
            model_name: Name of the Gemini model to use
            max_replan_attempts: Maximum number of replanning attempts
        """
        self.model = genai.GenerativeModel(model_name)
        self.task_planner = TaskPlanner(model_name)
        self.step_executor = StepExecutor()
        self.max_replan_attempts = max_replan_attempts
        self.logger = logging.getLogger("plan_execute_agent")
        
        # Progress callback for UI updates
        self.progress_callback: Optional[Callable] = None
    
    def execute(self, query: str) -> Dict[str, Any]:
        """
        Execute a complex query using Plan & Execute pattern.
        
        Args:
            query: User query to execute
            
        Returns:
            Execution result with plan, steps, and final answer
        """
        try:
            self.logger.info(f"Starting Plan & Execute for query: {query}")
            
            # Phase 1: Create execution plan
            plan = self.task_planner.create_plan(query)
            if not plan:
                return {
                    "success": False,
                    "result": None,
                    "error": "Failed to create execution plan",
                    "plan": [],
                    "steps": [],
                    "final_answer": "I couldn't create a plan for your request."
                }
            
            self._notify_progress("Plan created", {"plan": plan})
            
            # Phase 2: Execute plan steps
            execution_result = self._execute_plan(plan, query)
            
            # Phase 3: Synthesize final answer
            final_answer = self._synthesize_answer(query, plan, execution_result)
            
            return {
                "success": True,
                "result": execution_result,
                "error": None,
                "plan": plan,
                "steps": execution_result.get("steps", []),
                "final_answer": final_answer,
                "execution_summary": self._create_execution_summary(plan, execution_result)
            }
            
        except Exception as e:
            self.logger.error(f"Plan & Execute error: {str(e)}")
            return {
                "success": False,
                "result": None,
                "error": f"Execution failed: {str(e)}",
                "plan": [],
                "steps": [],
                "final_answer": f"I encountered an error while processing your request: {str(e)}"
            }
    
    def _execute_plan(self, plan: List[Dict[str, Any]], query: str) -> Dict[str, Any]:
        """
        Execute the plan steps.
        
        Args:
            plan: Execution plan
            query: Original query
            
        Returns:
            Execution result
        """
        context = {}
        executed_steps = []
        failed_steps = []
        
        self.logger.info(f"Executing plan with {len(plan)} steps")
        
        # Execute steps in order, handling dependencies
        for step in plan:
            step_num = step.get("step_num", 0)
            
            # Check if step can be executed
            if not self.step_executor.can_execute_step(step, context):
                self.logger.warning(f"Step {step_num} cannot be executed due to dependencies")
                step["status"] = "blocked"
                failed_steps.append(step)
                continue
            
            # Execute step
            self._notify_progress(f"Executing step {step_num}", {"step": step})
            
            result = self.step_executor.execute_step(step, context)
            
            if result["success"]:
                # Store result in context
                context[f"step_{step_num}"] = result["result"]
                executed_steps.append(step)
                self.logger.info(f"Step {step_num} completed successfully")
            else:
                # Handle step failure
                self.logger.warning(f"Step {step_num} failed: {result['error']}")
                failed_steps.append(step)
                
                # Try replanning if we have remaining attempts
                if len(failed_steps) == 1 and self.max_replan_attempts > 0:
                    self.logger.info("Attempting to replan due to step failure")
                    replan_result = self._replan_after_failure(query, plan, failed_steps, context)
                    if replan_result:
                        # Continue with replanned steps
                        for new_step in replan_result:
                            if new_step not in plan:
                                plan.append(new_step)
                        continue
        
        return {
            "context": context,
            "executed_steps": executed_steps,
            "failed_steps": failed_steps,
            "total_steps": len(plan),
            "success_rate": len(executed_steps) / len(plan) if plan else 0
        }
    
    def _replan_after_failure(self, query: str, original_plan: List[Dict[str, Any]], 
                            failed_steps: List[Dict[str, Any]], context: Dict[str, Any]) -> Optional[List[Dict[str, Any]]]:
        """
        Replan after step failure.
        
        Args:
            query: Original query
            original_plan: Original execution plan
            failed_steps: Steps that failed
            context: Current execution context
            
        Returns:
            New plan steps or None if replanning failed
        """
        try:
            # Create replanning prompt
            replan_prompt = f"""Original Query: {query}

Original Plan:
{self._format_plan_for_llm(original_plan)}

Failed Steps:
{self._format_failed_steps(failed_steps)}

Current Context:
{self._format_context_for_llm(context)}

The following steps failed. Create alternative steps to achieve the same goals. 
Output only the JSON array of new steps, no additional text."""
            
            response = self.model.generate_content(replan_prompt)
            if not response or not response.text:
                return None
            
            # Parse new steps
            import json
            new_steps = json.loads(response.text)
            
            if isinstance(new_steps, list) and len(new_steps) > 0:
                self.logger.info(f"Replanning created {len(new_steps)} new steps")
                return new_steps
            
            return None
            
        except Exception as e:
            self.logger.error(f"Replanning failed: {str(e)}")
            return None
    
    def _synthesize_answer(self, query: str, plan: List[Dict[str, Any]], 
                          execution_result: Dict[str, Any]) -> str:
        """
        Synthesize final answer from execution results.
        
        Args:
            query: Original query
            plan: Execution plan
            execution_result: Results from plan execution
            
        Returns:
            Final synthesized answer
        """
        try:
            # Create synthesis prompt
            synthesis_prompt = f"""User Query: {query}

Execution Plan:
{self._format_plan_for_llm(plan)}

Execution Results:
{self._format_execution_results(execution_result)}

Based on the execution results, provide a comprehensive and helpful answer to the user's query. 
Synthesize the information from all successful steps into a coherent response."""
            
            response = self.model.generate_content(synthesis_prompt)
            return response.text if response else "I completed the requested tasks but couldn't generate a proper response."
            
        except Exception as e:
            self.logger.error(f"Answer synthesis failed: {str(e)}")
            return "I completed the requested tasks but encountered an error while generating the final response."
    
    def _format_plan_for_llm(self, plan: List[Dict[str, Any]]) -> str:
        """
        Format plan for LLM consumption.
        
        Args:
            plan: Execution plan
            
        Returns:
            Formatted plan string
        """
        if not plan:
            return "No plan available."
        
        formatted = "Execution Plan:\n"
        for step in plan:
            formatted += f"Step {step.get('step_num', '?')}: {step.get('description', 'No description')}\n"
            formatted += f"  Tool: {step.get('tool', 'Unknown')}\n"
            formatted += f"  Parameters: {step.get('params', {})}\n"
            if step.get('depends_on'):
                formatted += f"  Depends on: {step['depends_on']}\n"
            formatted += "\n"
        
        return formatted
    
    def _format_failed_steps(self, failed_steps: List[Dict[str, Any]]) -> str:
        """
        Format failed steps for LLM consumption.
        
        Args:
            failed_steps: List of failed steps
            
        Returns:
            Formatted failed steps string
        """
        if not failed_steps:
            return "No failed steps."
        
        formatted = "Failed Steps:\n"
        for step in failed_steps:
            formatted += f"Step {step.get('step_num', '?')}: {step.get('description', 'No description')}\n"
            formatted += f"  Error: {step.get('error', 'Unknown error')}\n\n"
        
        return formatted
    
    def _format_context_for_llm(self, context: Dict[str, Any]) -> str:
        """
        Format execution context for LLM consumption.
        
        Args:
            context: Execution context
            
        Returns:
            Formatted context string
        """
        if not context:
            return "No context available."
        
        formatted = "Current Context:\n"
        for key, value in context.items():
            if isinstance(value, dict):
                summary = value.get('summary', 'No summary available')
                formatted += f"{key}: {summary}\n"
            else:
                formatted += f"{key}: {str(value)[:100]}...\n"
        
        return formatted
    
    def _format_execution_results(self, execution_result: Dict[str, Any]) -> str:
        """
        Format execution results for LLM consumption.
        
        Args:
            execution_result: Execution results
            
        Returns:
            Formatted results string
        """
        executed = execution_result.get("executed_steps", [])
        failed = execution_result.get("failed_steps", [])
        success_rate = execution_result.get("success_rate", 0)
        
        formatted = f"Execution Summary:\n"
        formatted += f"Success Rate: {success_rate:.1%}\n"
        formatted += f"Executed Steps: {len(executed)}\n"
        formatted += f"Failed Steps: {len(failed)}\n\n"
        
        if executed:
            formatted += "Successful Steps:\n"
            for step in executed:
                formatted += f"- Step {step.get('step_num', '?')}: {step.get('description', 'No description')}\n"
        
        if failed:
            formatted += "\nFailed Steps:\n"
            for step in failed:
                formatted += f"- Step {step.get('step_num', '?')}: {step.get('description', 'No description')}\n"
                formatted += f"  Error: {step.get('error', 'Unknown error')}\n"
        
        return formatted
    
    def _create_execution_summary(self, plan: List[Dict[str, Any]], 
                                 execution_result: Dict[str, Any]) -> str:
        """
        Create human-readable execution summary.
        
        Args:
            plan: Original plan
            execution_result: Execution results
            
        Returns:
            Execution summary string
        """
        executed = execution_result.get("executed_steps", [])
        failed = execution_result.get("failed_steps", [])
        success_rate = execution_result.get("success_rate", 0)
        
        summary = f"Plan & Execute Summary:\n"
        summary += f"Total Steps: {len(plan)}\n"
        summary += f"Executed: {len(executed)}\n"
        summary += f"Failed: {len(failed)}\n"
        summary += f"Success Rate: {success_rate:.1%}\n"
        
        if executed:
            summary += f"\nSuccessful Steps:\n"
            for step in executed:
                summary += f"✓ Step {step.get('step_num', '?')}: {step.get('description', 'No description')}\n"
        
        if failed:
            summary += f"\nFailed Steps:\n"
            for step in failed:
                summary += f"✗ Step {step.get('step_num', '?')}: {step.get('description', 'No description')}\n"
        
        return summary
    
    def _notify_progress(self, message: str, data: Dict[str, Any] = None):
        """
        Notify progress callback if available.
        
        Args:
            message: Progress message
            data: Additional progress data
        """
        if self.progress_callback:
            try:
                self.progress_callback(message, data)
            except Exception as e:
                self.logger.warning(f"Progress callback error: {str(e)}")
    
    def set_progress_callback(self, callback: Callable[[str, Dict], None]):
        """
        Set progress callback for UI updates.
        
        Args:
            callback: Progress callback function
        """
        self.progress_callback = callback
