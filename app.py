"""
Streamlit Web Interface for STEM Agent Framework
"""
import streamlit as st
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import UI_TITLE, UI_DESCRIPTION, AGENT_CONFIG
from agents import MathAgent, CodeAgent, ScienceAgent

# Page configuration
st.set_page_config(
    page_title=UI_TITLE,
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .agent-card {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .stButton>button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables"""
    if "messages" not in st.session_state:
        st.session_state.messages = {}
    if "current_agent" not in st.session_state:
        st.session_state.current_agent = None
    if "agent_instance" not in st.session_state:
        st.session_state.agent_instance = None


def create_agent(agent_type: str, model: str = None):
    """Create an agent instance"""
    if agent_type == "math":
        return MathAgent(model=model)
    elif agent_type == "code":
        return CodeAgent(model=model)
    elif agent_type == "science":
        return ScienceAgent(model=model)
    return None


def display_math_content(content: str):
    """Display content with LaTeX math rendering"""
    # Split content by $$ for block math
    parts = content.split("$$")
    for i, part in enumerate(parts):
        if i % 2 == 1:  # Odd indices are block math
            st.latex(part)
        else:
            # Check for inline math $...$
            inline_parts = part.split("$")
            for j, inline_part in enumerate(inline_parts):
                if j % 2 == 1:  # Odd indices are inline math
                    st.latex(inline_part)
                else:
                    st.write(inline_part)


def main():
    """Main application"""
    init_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">🔬 STEM Agent Framework</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">A multimodal AI assistant for Science, Technology, Engineering, and Mathematics</p>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Agent selection
        agent_type = st.selectbox(
            "Select Agent",
            options=["math", "code", "science"],
            format_func=lambda x: {
                "math": "📐 Math Agent",
                "code": "💻 Code Agent",
                "science": "🔬 Science Agent"
            }[x],
            help="Choose the specialized agent for your task"
        )
        
        # Model selection
        model = st.selectbox(
            "Select Model",
            options=["claude-sonnet-4-20250514", "claude-3-5-sonnet-20241022", "gpt-4o"],
            help="Choose the LLM model to use"
        )
        
        # API Key inputs
        st.subheader("🔑 API Keys")
        anthropic_key = st.text_input("Anthropic API Key", type="password")
        openai_key = st.text_input("OpenAI API Key", type="password")
        
        # Update environment variables
        if anthropic_key:
            os.environ["ANTHROPIC_API_KEY"] = anthropic_key
        if openai_key:
            os.environ["OPENAI_API_KEY"] = openai_key
        
        st.divider()
        
        # Agent description
        agent_info = AGENT_CONFIG.get(agent_type, {})
        st.markdown(f"""
        **{agent_info.get('name', agent_type.title())}**
        
        {agent_info.get('description', '')}
        
        **Capabilities:**
        """)
        
        # Show agent capabilities
        capabilities = {
            "math": [
                "Solve equations",
                "Compute derivatives & integrals",
                "Plot functions",
                "Step-by-step solutions"
            ],
            "code": [
                "Execute Python code",
                "Debug programs",
                "Analyze code structure",
                "Data visualization"
            ],
            "science": [
                "Unit conversions",
                "Physical constants",
                "Scientific calculations",
                "Physics problems"
            ]
        }
        
        for cap in capabilities.get(agent_type, []):
            st.markdown(f"- {cap}")
        
        st.divider()
        
        # Clear conversation button
        if st.button("🗑️ Clear Conversation"):
            if agent_type in st.session_state.messages:
                st.session_state.messages[agent_type] = []
            if st.session_state.agent_instance:
                st.session_state.agent_instance.clear_history()
            st.rerun()
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Chat interface
        st.header("💬 Chat")
        
        # Initialize agent if needed
        if st.session_state.current_agent != agent_type:
            try:
                with st.spinner("Initializing agent..."):
                    st.session_state.agent_instance = create_agent(agent_type, model)
                    st.session_state.current_agent = agent_type
                    if agent_type not in st.session_state.messages:
                        st.session_state.messages[agent_type] = []
            except Exception as e:
                st.error(f"Failed to initialize agent: {str(e)}")
                st.stop()
        
        # Display conversation history
        messages = st.session_state.messages.get(agent_type, [])
        for message in messages:
            with st.chat_message(message["role"]):
                if message["role"] == "user":
                    st.write(message["content"])
                else:
                    # Check if there's a plot
                    if "plot" in message and message["plot"]:
                        import base64
                        from io import BytesIO
                        try:
                            img_data = base64.b64decode(message["plot"])
                            st.image(BytesIO(img_data))
                        except:
                            pass
                    st.markdown(message["content"])
        
        # Chat input
        if prompt := st.chat_input("Ask a question..."):
            # Display user message
            messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.write(prompt)
            
            # Get agent response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        agent = st.session_state.agent_instance
                        response = agent.chat(prompt)
                        st.markdown(response)
                        
                        # Store response
                        messages.append({
                            "role": "assistant",
                            "content": response
                        })
                    except Exception as e:
                        error_msg = f"Error: {str(e)}"
                        st.error(error_msg)
                        messages.append({"role": "assistant", "content": error_msg})
    
    with col2:
        # Quick actions panel
        st.header("⚡ Quick Actions")
        
        quick_actions = {
            "math": [
                ("Solve quadratic", "Solve the equation x² - 5x + 6 = 0"),
                ("Derivative", "Find the derivative of sin(x²)"),
                ("Integral", "Compute the integral of x³"),
                ("Plot function", "Plot y = sin(x) from -π to π"),
                ("Limit", "Find the limit of sin(x)/x as x approaches 0")
            ],
            "code": [
                ("Sort algorithm", "Write a Python function to sort a list"),
                ("Prime checker", "Write code to check if a number is prime"),
                ("Fibonacci", "Generate Fibonacci sequence"),
                ("Plot data", "Create a bar chart of sample data"),
                ("Debug code", "Debug this code: x = [1,2,3]; print(x[5])")
            ],
            "science": [
                ("Convert units", "Convert 100 km to miles"),
                ("Light speed", "How long does light take to travel from Sun to Earth?"),
                ("Temperature", "Convert 25°C to Fahrenheit"),
                ("Kinetic energy", "Calculate kinetic energy of a 2kg object at 5m/s"),
                ("Physical constant", "What is the value of Planck's constant?")
            ]
        }
        
        for title, action_prompt in quick_actions.get(agent_type, []):
            if st.button(title, key=f"quick_{title}"):
                st.session_state.quick_prompt = action_prompt
                st.rerun()
        
        st.divider()
        
        # Example problems
        st.header("📚 Example Problems")
        
        examples = {
            "math": """
**Calculus:**
Find ∫x²·sin(x)dx

**Algebra:**
Solve: 2x + 3y = 7, x - y = 1

**Trigonometry:**
Prove: sin²(x) + cos²(x) = 1
            """,
            "code": """
**Data Processing:**
```python
data = [1, 5, 3, 8, 2]
# Calculate mean, median, mode
```

**Algorithm:**
Implement binary search

**Visualization:**
Create a scatter plot with trend line
            """,
            "science": """
**Physics:**
Calculate the gravitational force between Earth and Moon.

**Chemistry:**
How many moles in 18g of water?

**Biology:**
Explain the process of photosynthesis.
            """
        }
        
        st.markdown(examples.get(agent_type, ""))


def run_streamlit():
    """Entry point for running the Streamlit app"""
    main()


if __name__ == "__main__":
    main()