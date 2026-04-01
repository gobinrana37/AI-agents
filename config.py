"""
Configuration for STEM Agent Framework
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Model Configuration
DEFAULT_MODEL = "claude-sonnet-4-20250514"  # or "gpt-4o"
MAX_TOKENS = 4096
TEMPERATURE = 0.7

# Agent Configuration
AGENT_CONFIG = {
    "math_agent": {
        "name": "MathAgent",
        "description": "Specialized in solving mathematical problems, equations, and proofs",
        "system_prompt": """You are a mathematical reasoning expert. You can:
- Solve equations (algebraic, differential, integral)
- Perform symbolic computations
- Explain mathematical concepts step-by-step
- Generate visualizations for mathematical functions
Always show your work and provide clear explanations.""",
        "tools": ["solve_equation", "plot_function", "calculate", "latex_render"]
    },
    "code_agent": {
        "name": "CodeAgent", 
        "description": "Specialized in programming, debugging, and code analysis",
        "system_prompt": """You are a programming expert. You can:
- Write clean, efficient code in multiple languages
- Debug and fix code issues
- Explain code logic and best practices
- Create data visualizations
Always include comments and handle edge cases.""",
        "tools": ["execute_code", "analyze_code", "plot_data"]
    },
    "science_agent": {
        "name": "ScienceAgent",
        "description": "Specialized in physics, chemistry, biology, and scientific analysis",
        "system_prompt": """You are a scientific reasoning expert. You can:
- Explain scientific concepts and phenomena
- Perform calculations with units and conversions
- Analyze experimental data
- Generate scientific visualizations
Use proper scientific notation and cite relevant principles.""",
        "tools": ["unit_convert", "plot_function", "execute_code", "analyze_data"]
    },
    "engineering_agent": {
        "name": "EngineeringAgent",
        "description": "Specialized in engineering design, optimization, and simulation",
        "system_prompt": """You are an engineering expert. You can:
- Design and optimize systems
- Perform engineering calculations
- Create technical diagrams and visualizations
- Analyze trade-offs and constraints
Consider safety, efficiency, and practical constraints.""",
        "tools": ["execute_code", "plot_function", "optimize", "simulate"]
    }
}

# Tool Configuration
CODE_EXECUTION_TIMEOUT = 30  # seconds
MAX_PLOT_POINTS = 10000
PLOT_DPI = 150

# Memory Configuration
MEMORY_WINDOW = 10  # Number of conversation turns to remember
ENABLE_RAG = True
CHROMA_PERSIST_DIR = "./chroma_db"

# UI Configuration
UI_TITLE = "STEM Agent Framework"
UI_DESCRIPTION = "A multimodal AI agent for Science, Technology, Engineering, and Mathematics"