"""
Enhanced AI Agent with Tools & Actions System.
Integrates ReAct and Plan & Execute patterns with comprehensive tool capabilities.
"""

import streamlit as st
import google.generativeai as genai
from datetime import datetime
import os
import json
import time
import logging

# Import our custom components
from agents.react_agent import ReactAgent
from agents.plan_execute_agent import PlanExecuteAgent
from tools.tool_registry import ToolRegistry
from config import config

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.logging_settings["level"]),
    format=config.logging_settings["format"]
)

# Configure Gemini
api_key = config.gemini_api_key
if api_key == "YOUR_GEMINI_API_KEY":
    st.error("⚠️ Please set your GEMINI_API_KEY environment variable or update config.py")
    st.stop()

genai.configure(api_key=api_key)

# Initialize components
tool_registry = ToolRegistry()
react_agent = ReactAgent(config.default_model)
plan_execute_agent = PlanExecuteAgent(config.default_model)

# Initialize session state
if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = []
if 'tool_usage_stats' not in st.session_state:
    st.session_state.tool_usage_stats = {}
if 'agent_mode' not in st.session_state:
    st.session_state.agent_mode = "ReAct"
if 'enabled_tools' not in st.session_state:
    st.session_state.enabled_tools = {tool: True for tool in tool_registry.get_available_tools()}
if 'example_question' not in st.session_state:
    st.session_state.example_question = None

def main():
    """Main Streamlit application."""
    # Page configuration
    st.set_page_config(
        page_title=config.ui_settings["page_title"],
        page_icon=config.ui_settings["page_icon"],
        layout=config.ui_settings["layout"],
        initial_sidebar_state=config.ui_settings["sidebar_state"]
    )
    
    # Custom CSS
    st.markdown(get_custom_css(), unsafe_allow_html=True)
    
    # Header
    render_header()
    
    # Sidebar
    render_sidebar()
    
    # Main content
    render_main_content()

def get_custom_css():
    """Get custom CSS for enhanced styling."""
    return """
    <style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
    }
    .chat-container {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 4px solid #667eea;
    }
    .user-message {
        color: black;
        background-color: #e3f2fd;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid #2196f3;
    }
    .agent-message {
        color: black;
        background-color: #f3e5f5;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid #9c27b0;
    }
    .thinking-box {
        background-color: #fff3e0;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid #ff9800;
        font-style: italic;
    }
    .tool-execution {
        background-color: #e8f5e8;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid #4caf50;
    }
    .tool-error {
        background-color: #ffebee;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid #f44336;
    }
    .plan-step {
        background-color: #f5f5f5;
        padding: 0.5rem;
        border-radius: 5px;
        margin: 0.25rem 0;
        border-left: 3px solid #2196f3;
    }
    .plan-step.completed {
        border-left-color: #4caf50;
        background-color: #e8f5e8;
    }
    .plan-step.failed {
        border-left-color: #f44336;
        background-color: #ffebee;
    }
    .stats-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .progress-bar {
        background-color: #e0e0e0;
        border-radius: 10px;
        overflow: hidden;
        margin: 0.5rem 0;
    }
    .progress-fill {
        background-color: #4caf50;
        height: 20px;
        transition: width 0.3s ease;
    }
    </style>
    """

def render_header():
    """Render the main header."""
    st.markdown("""
    <div class="main-header">
        <h1>🤖 AI Agent with Tools & Actions</h1>
        <p>Advanced ReAct Pattern + Plan & Execute + Comprehensive Tool System</p>
    </div>
    """, unsafe_allow_html=True)

def render_sidebar():
    """Render the sidebar with settings and controls."""
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Agent mode selection
        st.subheader("🧠 Agent Mode")
        agent_mode = st.radio(
            "Choose Agent Pattern:",
            ["ReAct", "Plan & Execute"],
            index=0 if st.session_state.agent_mode == "ReAct" else 1
        )
        st.session_state.agent_mode = agent_mode
        
        # Model selection
        st.subheader("🤖 Model Settings")
        model_option = st.selectbox(
            "Choose Model:",
            config.available_models,
            index=config.available_models.index(config.default_model)
        )
        
        # Tool configuration
        st.subheader("🔧 Tool Configuration")
        st.write("Enable/disable specific tools:")
        
        for tool_name in tool_registry.get_available_tools():
            st.session_state.enabled_tools[tool_name] = st.checkbox(
                f"🔧 {tool_name.replace('_', ' ').title()}",
                value=st.session_state.enabled_tools.get(tool_name, True),
                key=f"tool_{tool_name}"
            )
        
        # Conversation settings
        st.subheader("💬 Conversation")
        show_thinking = st.checkbox(
            "Show thinking process", 
            value=config.ui_settings["show_thinking_process"]
        )
        show_tool_execution = st.checkbox(
            "Show tool execution", 
            value=config.ui_settings["show_tool_execution"]
        )
        max_history = st.slider(
            "Max conversation history", 
            1, 
            config.ui_settings["max_conversation_history"], 
            5
        )
        
        # Statistics
        if st.session_state.conversation_history:
            render_statistics()
        
        # Clear conversation button
        if st.button("🗑️ Clear History", use_container_width=True):
            st.session_state.conversation_history = []
            st.session_state.tool_usage_stats = {}
            st.rerun()

def render_statistics():
    """Render usage statistics."""
    total_conversations = len(st.session_state.conversation_history)
    total_tools = sum(st.session_state.tool_usage_stats.values())
    
    st.markdown(f"""
    <div class="stats-container">
        <h4>📊 Statistics</h4>
        <p>Total Conversations: {total_conversations}</p>
        <p>Tools Used: {total_tools}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Tool usage breakdown
    if st.session_state.tool_usage_stats:
        st.subheader("🔧 Tool Usage")
        for tool, count in st.session_state.tool_usage_stats.items():
            st.write(f"• {tool}: {count}")

def render_main_content():
    """Render the main content area."""
    # Chat interface
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.subheader("💬 Chat with AI Agent")
        
        # Handle example question if set
        default_value = ""
        if st.session_state.example_question:
            default_value = st.session_state.example_question
            # Clear it after using
            st.session_state.example_question = None
        
        user_input = st.text_area(
            "Ask me anything:",
            placeholder="Type your question here...",
            height=100,
            key="user_input",
            value=default_value
        )
    
    with col2:
        st.write("")  # Spacing
        send_button = st.button("🚀 Send", type="primary", use_container_width=True)
        if st.button("🎲 Example", use_container_width=True):
            examples = get_example_questions()
            st.session_state.example_question = examples[0]
            st.rerun()
    
    # Handle input
    if send_button and user_input:
        process_user_input(user_input)
    
    # Show example questions if no conversation
    if not st.session_state.conversation_history:
        render_example_questions()
    
    # Conversation history
    render_conversation_history()

def get_example_questions():
    """Get example questions based on agent mode."""
    if st.session_state.agent_mode == "ReAct":
        return [
            "What's the weather in Paris today?",
            "Calculate 15% tip on $84.50",
            "What time is it in Tokyo?",
            "Search for Python web frameworks",
            "Write a haiku about AI"
        ]
    else:  # Plan & Execute
        return [
            "Research top 3 Python web frameworks and save findings",
            "Calculate compound interest and create a report",
            "Get current time in multiple timezones and save to file",
            "Search for AI news and summarize the top stories",
            "Create a simple Python script and save it"
        ]

def render_example_questions():
    """Render example questions."""
    st.info("💡 Start a conversation by typing a message above!")
    
    st.subheader("💡 Try asking:")
    examples = get_example_questions()
    
    for example in examples:
        if st.button(f"💬 {example}", key=f"example_{example}"):
            # Use a different approach to set the input
            st.session_state.example_question = example
            st.rerun()

def process_user_input(user_input: str):
    """Process user input with selected agent."""
    with st.spinner("🤔 Agent is thinking..."):
        start_time = time.time()
        
        if st.session_state.agent_mode == "ReAct":
            result = process_with_react(user_input)
        else:
            result = process_with_plan_execute(user_input)
        
        execution_time = time.time() - start_time
        
        # Add to conversation history
        st.session_state.conversation_history.append({
            "user": user_input,
            "agent": result["response"],
            "thinking": result.get("thinking", ""),
            "tool_usage": result.get("tool_usage", 0),
            "iterations": result.get("iterations", 0),
            "execution_time": execution_time,
            "timestamp": datetime.now(),
            "agent_mode": st.session_state.agent_mode
        })
        
        # Update tool usage stats
        update_tool_usage_stats(result)

def process_with_react(user_input: str):
    """Process input with ReAct agent."""
    try:
        result = react_agent.chat(user_input)
        return result
    except Exception as e:
        return {
            "thinking": f"ReAct agent error: {str(e)}",
            "response": f"Sorry, I encountered an error: {str(e)}. Please try again.",
            "tool_usage": 0,
            "iterations": 0
        }

def process_with_plan_execute(user_input: str):
    """Process input with Plan & Execute agent."""
    try:
        # Set up progress callback
        progress_container = st.empty()
        
        def progress_callback(message, data):
            progress_container.info(f"🔄 {message}")
        
        plan_execute_agent.set_progress_callback(progress_callback)
        
        result = plan_execute_agent.execute(user_input)
        
        # Clear progress
        progress_container.empty()
        
        return {
            "thinking": result.get("execution_summary", ""),
            "response": result.get("final_answer", "No response generated"),
            "tool_usage": len(result.get("steps", [])),
            "iterations": len(result.get("plan", [])),
            "plan": result.get("plan", []),
            "steps": result.get("steps", [])
        }
    except Exception as e:
        return {
            "thinking": f"Plan & Execute agent error: {str(e)}",
            "response": f"Sorry, I encountered an error: {str(e)}. Please try again.",
            "tool_usage": 0,
            "iterations": 0
        }

def update_tool_usage_stats(result):
    """Update tool usage statistics."""
    # This would be implemented based on the actual tool usage tracking
    # For now, we'll use a simple counter
    if result.get("tool_usage", 0) > 0:
        if "tools_used" not in st.session_state.tool_usage_stats:
            st.session_state.tool_usage_stats["tools_used"] = 0
        st.session_state.tool_usage_stats["tools_used"] += result["tool_usage"]

def render_conversation_history():
    """Render conversation history."""
    if not st.session_state.conversation_history:
        return
    
    st.subheader("📚 Recent Conversations")
    
    for i, conv in enumerate(reversed(st.session_state.conversation_history[-5:])):
        with st.container():
            # User message
            st.markdown(f"""
            <div class="user-message">
                <strong>👤 You:</strong> {conv['user']}
            </div>
            """, unsafe_allow_html=True)
            
            # Agent response
            st.markdown(f"""
            <div class="agent-message">
                <strong>🤖 Agent ({conv.get('agent_mode', 'Unknown')}):</strong> {conv['agent']}
            </div>
            """, unsafe_allow_html=True)
            
            # Show thinking process if enabled
            if conv.get('thinking') and st.checkbox(f"Show thinking for conversation {i+1}", key=f"thinking_{i}"):
                st.markdown(f"""
                <div class="thinking-box">
                    {conv['thinking']}
                </div>
                """, unsafe_allow_html=True)
            
            # Show plan if available (Plan & Execute mode)
            if conv.get('plan') and st.checkbox(f"Show execution plan for conversation {i+1}", key=f"plan_{i}"):
                render_execution_plan(conv['plan'])
            
            # Metadata
            timestamp = conv['timestamp'].strftime("%Y-%m-%d %H:%M:%S")
            execution_time = conv.get('execution_time', 0)
            tool_usage = conv.get('tool_usage', 0)
            
            metadata = f"🕒 {timestamp} | ⏱️ {execution_time:.2f}s | 🔧 {tool_usage} tools"
            st.caption(metadata)
            st.markdown("---")

def render_execution_plan(plan):
    """Render execution plan visualization."""
    st.subheader("📋 Execution Plan")
    
    for step in plan:
        status = step.get("status", "pending")
        status_icon = "✅" if status == "completed" else "❌" if status == "failed" else "⏳"
        
        st.markdown(f"""
        <div class="plan-step {status}">
            {status_icon} Step {step.get('step_num', '?')}: {step.get('description', 'No description')}
        </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()