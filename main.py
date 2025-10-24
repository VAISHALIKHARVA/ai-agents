import streamlit as st
import google.generativeai as genai
from datetime import datetime
import os

# Configure Gemini
api_key = "AIzaSyDNbwBE17Bt-DeSpg7U2aVT4RJM1yAKj-k"

genai.configure(api_key=api_key)

class SimpleAIAgent:
    def __init__(self, model_name='gemini-2.0-flash'):
        self.model = genai.GenerativeModel(model_name)
        if 'conversation_history' not in st.session_state:
            st.session_state.conversation_history = []
    
    def react_pattern(self, user_query):
        """Simple ReAct implementation"""
        
        try:
            # THINK
            thinking_prompt = f"""
            User Query: {user_query}
            
            Think step by step:
            1. What is the user asking for?
            2. What action should I take?
            3. How can I best help them?
            
            Reasoning:
            """
            
            thinking_response = self.model.generate_content(thinking_prompt)
            thinking = thinking_response.text if thinking_response else "Unable to generate thinking process."
            
            # ACT (for now, just generate response)
            action_prompt = f"""
            Based on this thinking: {thinking}
            
            Now provide a helpful response to: {user_query}
            """
            
            response_obj = self.model.generate_content(action_prompt)
            response = response_obj.text if response_obj else "Unable to generate response."
            
            return {
                "thinking": thinking,
                "response": response
            }
            
        except Exception as e:
            return {
                "thinking": f"Error in thinking process: {str(e)}",
                "response": f"Sorry, I encountered an error: {str(e)}. Please try again."
            }
    
    def chat(self, user_input):
        # Use ReAct pattern
        result = self.react_pattern(user_input)
        
        # Add to conversation history
        st.session_state.conversation_history.append({
            "user": user_input,
            "agent": result["response"],
            "thinking": result["thinking"],
            "timestamp": datetime.now()
        })
        
        return result

# Streamlit UI
def main():
    # Page configuration
    st.set_page_config(
        page_title="AI Agent with Gemini",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for better styling
    st.markdown("""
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
        background-color: #e3f2fd;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid #2196f3;
    }
    .agent-message {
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
    .stats-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🤖 AI Agent with Gemini</h1>
        <p>Advanced ReAct Pattern + Memory System</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Model selection
        model_option = st.selectbox(
            "Choose Model:",
            ["gemini-2.0-flash", "gemini-2.5-flash", "gemini-2.0-pro"],
            index=0
        )
        
        # Conversation settings
        st.subheader("💬 Conversation")
        show_thinking = st.checkbox("Show thinking process", value=True)
        max_history = st.slider("Max conversation history", 1, 20, 5)
        
        # Stats
        if st.session_state.conversation_history:
            st.markdown("""
            <div class="stats-container">
                <h4>📊 Stats</h4>
                <p>Total Conversations: {}</p>
            </div>
            """.format(len(st.session_state.conversation_history)), unsafe_allow_html=True)
        
        # Clear conversation button
        if st.button("🗑️ Clear History"):
            st.session_state.conversation_history = []
            st.rerun()
    
    # Initialize agent with selected model
    agent = SimpleAIAgent(model_option)
    
    # Main chat interface
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.subheader("💬 Chat with AI Agent")
        user_input = st.text_area(
            "Ask me anything:",
            placeholder="Type your question here...",
            height=100,
            key="user_input"
        )
    
    with col2:
        st.write("")  # Spacing
        send_button = st.button("🚀 Send", type="primary", use_container_width=True)
        if st.button("🎲 Example", use_container_width=True):
            examples = [
                "What is the capital of France?",
                "Explain quantum computing in simple terms",
                "Write a short poem about AI",
                "What are the benefits of renewable energy?"
            ]
            st.session_state.example_question = examples[0]
            st.rerun()
    
    # Handle input
    if send_button and user_input:
        with st.spinner("🤔 Agent is thinking..."):
            result = agent.chat(user_input)
            
            # Display response
            st.markdown(f"""
            <div class="chat-container">
                <h4>🤖 Agent Response:</h4>
                <div class="agent-message">{result["response"]}</div>
            </div>
            """, unsafe_allow_html=True)
            
            # Show thinking process if enabled
            if show_thinking:
                with st.expander("🧠 Agent's Thinking Process", expanded=False):
                    st.markdown(f"""
                    <div class="thinking-box">
                        {result["thinking"]}
                    </div>
                    """, unsafe_allow_html=True)
    
    # Conversation history
    if st.session_state.conversation_history:
        st.subheader("📚 Recent Conversations")
        
        # Show recent conversations
        recent_conversations = st.session_state.conversation_history[-max_history:]
        
        for i, conv in enumerate(reversed(recent_conversations)):
            with st.container():
                st.markdown(f"""
                <div class="user-message">
                    <strong>👤 You:</strong> {conv['user']}
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown(f"""
                <div class="agent-message">
                    <strong>🤖 Agent:</strong> {conv['agent']}
                </div>
                """, unsafe_allow_html=True)
                
                # Timestamp
                timestamp = conv['timestamp'].strftime("%Y-%m-%d %H:%M:%S")
                st.caption(f"🕒 {timestamp}")
                st.markdown("---")
    else:
        st.info("💡 Start a conversation by typing a message above!")
        
        # Show example questions
        st.subheader("💡 Try asking:")
        examples = [
            "What is machine learning?",
            "Write a haiku about technology",
            "Explain the water cycle",
            "What are the benefits of exercise?",
            "How does photosynthesis work?"
        ]
        
        for example in examples:
            if st.button(f"💬 {example}", key=f"example_{example}"):
                st.session_state.user_input = example
                st.rerun()

if __name__ == "__main__":
    main()
