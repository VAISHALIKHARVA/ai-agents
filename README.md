# AI Agent with Tools & Actions System

A comprehensive AI Agent system that implements both ReAct (Reasoning and Acting) and Plan & Execute patterns with extensive tool capabilities.

## 🚀 Features

### Agent Patterns
- **ReAct Pattern**: Step-by-step reasoning with tool usage
- **Plan & Execute Pattern**: Complex task decomposition and execution

### Tools & Capabilities
- **Web Search**: Google Custom Search API integration
- **Calculator**: Safe mathematical operations
- **DateTime**: Date/time operations and timezone conversions
- **File Operations**: Safe file read/write with security restrictions
- **Code Executor**: Safe Python code execution with sandboxing
- **API Caller**: HTTP requests with retry logic
- **Tool Registry**: Centralized tool management

### UI Features
- **Modern Streamlit Interface**: Professional, responsive design
- **Agent Mode Selection**: Choose between ReAct and Plan & Execute
- **Tool Configuration**: Enable/disable specific tools
- **Real-time Visualization**: Tool execution and progress tracking
- **Conversation History**: Persistent chat history with metadata
- **Statistics**: Tool usage and performance metrics

## 📁 Project Structure

```
ai-agents/
├── agents/                 # Agent implementations
│   ├── react_agent.py     # ReAct pattern agent
│   └── plan_execute_agent.py # Plan & Execute agent
├── tools/                  # Tool implementations
│   ├── base_tool.py       # Base tool class
│   ├── web_search.py      # Web search tool
│   ├── calculator.py      # Calculator tool
│   ├── datetime_tool.py   # DateTime operations
│   ├── file_operations.py # File operations
│   ├── code_executor.py   # Code execution
│   ├── api_caller.py      # API requests
│   └── tool_registry.py   # Tool management
├── planners/               # Task planning
│   └── task_planner.py    # Plan generation
├── executors/              # Step execution
│   └── step_executor.py   # Step execution logic
├── prompts/                # Prompt templates
│   └── templates.py       # All prompt templates
├── data/                   # Safe file operations directory
│   └── README.md          # Data directory info
├── main.py                # Main Streamlit application
├── config.py              # Configuration management
├── requirements.txt       # Dependencies
└── README.md             # This file
```

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd ai-agents
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv env
   source env/bin/activate  # On Windows: env\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up API keys** (optional):
   ```bash
   # For Google Search (optional - has fallback)
   export GOOGLE_SEARCH_API_KEY="your_api_key"
   export GOOGLE_SEARCH_ENGINE_ID="your_engine_id"
   
   # For Gemini (required)
   export GEMINI_API_KEY="AIzaSyDNbwBE17Bt-DeSpg7U2aVT4RJM1yAKj-k"
   ```

## 🚀 Usage

### Basic Usage
```bash
streamlit run main.py
```

### Configuration
Edit `config.py` to customize:
- Model settings
- Tool configurations
- Security settings
- UI preferences

### Example Queries

**ReAct Pattern**:
- "What's the weather in Paris today?"
- "Calculate 15% tip on $84.50"
- "What time is it in Tokyo?"

**Plan & Execute Pattern**:
- "Research top 3 Python web frameworks and save findings"
- "Calculate compound interest and create a report"
- "Get current time in multiple timezones and save to file"

## 🔧 Tool System

### Available Tools

1. **Web Search** (`web_search`)
   - Google Custom Search API integration
   - Fallback to mock results if API not configured
   - Rate limiting and error handling

2. **Calculator** (`calculator`)
   - Safe mathematical expression evaluation
   - Support for basic and advanced operations
   - Input sanitization and security

3. **DateTime** (`datetime`)
   - Current date/time retrieval
   - Timezone conversions
   - Date calculations and formatting

4. **File Operations** (`file_operations`)
   - Safe file read/write operations
   - Restricted to `./data/` directory
   - Support for text, JSON, CSV files

5. **Code Executor** (`code_executor`)
   - Safe Python code execution
   - Sandboxed environment
   - Timeout and resource limits

6. **API Caller** (`api_caller`)
   - HTTP GET/POST requests
   - Retry logic and error handling
   - Security restrictions

### Tool Security

- **File Operations**: Restricted to `./data/` directory
- **Code Execution**: Sandboxed with blocked dangerous modules
- **API Calls**: Timeout limits and domain restrictions
- **Input Validation**: All tools validate inputs
- **Logging**: All tool executions are logged

## 🧠 Agent Patterns

### ReAct Pattern
1. **THINK**: Analyze user query and decide on action
2. **ACTION**: Execute appropriate tool with parameters
3. **OBSERVE**: Process tool results
4. **REASON**: Decide if more actions needed or provide answer

### Plan & Execute Pattern
1. **PLAN**: Break down complex query into steps
2. **EXECUTE**: Execute each step with tools
3. **SYNTHESIZE**: Combine results into final answer
4. **REPLAN**: Handle failures with alternative approaches

## ⚙️ Configuration

### Environment Variables
```bash
# Required
GEMINI_API_KEY=AIzaSyDNbwBE17Bt-DeSpg7U2aVT4RJM1yAKj-k

# Optional
GOOGLE_SEARCH_API_KEY=your_search_api_key
GOOGLE_SEARCH_ENGINE_ID=your_engine_id
DEFAULT_MODEL=gemini-2.0-flash
LOG_LEVEL=INFO
```

### Tool Settings
- **Web Search**: Max results, timeout, rate limiting
- **Calculator**: Precision, timeout
- **File Operations**: Directory, size limits, allowed extensions
- **Code Executor**: Timeout, memory limits, blocked modules
- **API Caller**: Timeout, retry logic, blocked domains

## 🔒 Security Features

- **Sandboxed Code Execution**: Restricted Python environment
- **File Access Control**: Limited to data directory
- **Input Validation**: All inputs are validated
- **API Security**: Timeout and domain restrictions
- **Logging**: Comprehensive audit trail

## 📊 Monitoring & Statistics

- **Tool Usage**: Track which tools are used most
- **Execution Times**: Monitor performance
- **Error Rates**: Track tool failures
- **Conversation History**: Persistent chat logs

## 🐛 Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed
2. **API Key Issues**: Check environment variables
3. **Tool Failures**: Check tool configuration
4. **File Permission Errors**: Ensure data directory is writable

### Debug Mode
Set `LOG_LEVEL=DEBUG` in environment for detailed logging.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Google Gemini API for LLM capabilities
- Streamlit for the web interface
- All open-source dependencies

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the logs for error details
3. Open an issue on GitHub
4. Check the documentation

---

**Built with ❤️ using Python, Streamlit, and Google Gemini**
