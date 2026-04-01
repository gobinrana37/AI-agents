# STEM Agent Framework

A multimodal AI agent framework for **Science, Technology, Engineering, and Mathematics** built with Claude and GPT-4 APIs.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## 🌟 Features

- **Multi-Agent Architecture**: Specialized agents for different STEM domains
- **Mathematical Tools**: Symbolic computation, equation solving, calculus
- **Code Execution**: Safe Python code execution with debugging
- **Visualization**: Plotting and graphing capabilities
- **Multimodal Input**: Support for text and images
- **Web Interface**: Easy-to-use Streamlit UI

## 📦 Installation

```bash
# Clone or navigate to the framework directory
cd stem_agent_framework

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## 🔑 Configuration

Create a `.env` file in the project root:

```env
ANTHROPIC_API_KEY=your_anthropic_key_here
OPENAI_API_KEY=your_openai_key_here
```

Or enter API keys directly in the web interface.

## 🚀 Quick Start

### Web Interface

```bash
streamlit run app.py
```

### Python API

```python
from agents import MathAgent, CodeAgent, ScienceAgent

# Create an agent
math_agent = MathAgent()

# Solve a problem
result = math_agent.solve("Find the derivative of x³ + 2x² - 5x + 1")
print(result)

# Plot a function
result = math_agent.chat("Plot y = sin(x) from -2π to 2π")
```

## 🤖 Available Agents

### 📐 Math Agent

Specialized in mathematical reasoning and problem solving.

```python
from agents import MathAgent

agent = MathAgent()

# Solve equations
agent.chat("Solve x² - 5x + 6 = 0")

# Compute derivatives
agent.chat("Find the derivative of sin(x²)")

# Compute integrals
agent.chat("Integrate x³ from 0 to 5")

# Plot functions
agent.chat("Plot y = e^(-x²) from -3 to 3")
```

**Tools:**
- `solve_equation` - Solve algebraic equations
- `differentiate` - Compute derivatives
- `integrate` - Compute integrals
- `compute_limit` - Calculate limits
- `plot_function` - Generate function plots
- `calculate` - Numerical calculations

### 💻 Code Agent

Specialized in programming and code analysis.

```python
from agents import CodeAgent

agent = CodeAgent()

# Execute code
agent.run_code("""
import numpy as np
data = np.random.randn(1000)
print(f"Mean: {data.mean():.3f}, Std: {data.std():.3f}")
""")

# Debug code
agent.debug("def add(a, b): return a - b", "Expected 5 from add(2,3) but got -1")

# Explain code
agent.explain("list comprehension: [x**2 for x in range(10)]")
```

**Tools:**
- `execute_code` - Execute Python code safely
- `analyze_code` - Analyze code structure
- `debug_code` - Debug and fix issues
- `plot_data` - Create data visualizations

### 🔬 Science Agent

Specialized in scientific reasoning and calculations.

```python
from agents import ScienceAgent

agent = ScienceAgent()

# Unit conversions
agent.convert(100, "km", "mi")

# Physics problems
agent.solve("Calculate the gravitational force between Earth and Moon")

# Get physical constants
agent.chat("What is the speed of light in m/s?")
```

**Tools:**
- `unit_convert` - Convert between units
- `get_constant` - Get physical constants
- `execute_code` - Run scientific computations
- `plot_function` - Visualize functions

## 🏗️ Architecture

```
stem_agent_framework/
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── app.py                 # Streamlit web interface
├── .env                   # API keys (create this)
│
├── core/
│   ├── __init__.py
│   └── base_agent.py      # Base agent class
│
├── agents/
│   ├── __init__.py
│   ├── math_agent.py      # Mathematical agent
│   ├── code_agent.py      # Programming agent
│   └── science_agent.py   # Scientific agent
│
└── tools/
    ├── __init__.py
    ├── math_tools.py      # Mathematical tools
    ├── code_tools.py      # Code execution tools
    └── visualization_tools.py  # Plotting tools
```

## 🔧 Adding Custom Tools

```python
from core.base_agent import BaseAgent

class MyCustomAgent(BaseAgent):
    def _register_tools(self):
        self.register_tool("my_tool", self.my_custom_function)
    
    def my_custom_function(self, param: str) -> dict:
        """Custom tool implementation"""
        return {"result": f"Processed: {param}"}
```

## 📊 Example Use Cases

### Calculus Problem

```python
agent = MathAgent()

# Find the area under a curve
result = agent.chat("""
Find the area under the curve y = x² from x = 0 to x = 3.
Show the calculation steps and plot the area.
""")
```

### Data Analysis

```python
agent = CodeAgent()

result = agent.run_code("""
import pandas as pd
import numpy as np

# Generate sample data
df = pd.DataFrame({
    'x': np.linspace(0, 10, 100),
    'y': np.sin(np.linspace(0, 10, 100))
})

# Calculate statistics
print(df.describe())
""")
```

### Physics Calculation

```python
agent = ScienceAgent()

result = agent.solve("""
A ball is thrown upward with initial velocity 20 m/s.
Calculate:
1. Maximum height
2. Time to reach maximum height
3. Total time in air
""")
```

## 🛡️ Safety Features

- **Code Sandboxing**: Code execution is restricted to safe operations
- **Blocked Imports**: Dangerous modules (os, subprocess, socket) are blocked
- **Input Validation**: All inputs are validated before processing
- **Timeout Protection**: Code execution has configurable timeouts

## 🎯 Supported Models

| Model | Provider | Best For |
|-------|----------|----------|
| Claude Sonnet 4 | Anthropic | Complex reasoning, code |
| Claude 3.5 Sonnet | Anthropic | Fast, efficient |
| GPT-4o | OpenAI | General purpose |

## 📝 License

MIT License - feel free to use and modify for your projects.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

## 📚 Further Reading

- [Anthropic API Documentation](https://docs.anthropic.com/)
- [OpenAI API Documentation](https://platform.openai.com/docs)
- [SymPy Documentation](https://docs.sympy.org/)
- [Streamlit Documentation](https://docs.streamlit.io/)