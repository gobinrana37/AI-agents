"""
Code Agent - Specialized agent for programming and code analysis
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.base_agent import BaseAgent
from tools.code_tools import execute_code, analyze_code, explain_code, debug_code
from tools.visualization_tools import plot_data, plot_histogram
import config


class CodeAgent(BaseAgent):
    """
    Specialized agent for programming, debugging, and code analysis.
    
    Capabilities:
    - Write and execute Python code
    - Debug and fix code issues
    - Explain code logic
    - Create data visualizations
    """
    
    def __init__(self, model: str = None):
        agent_config = config.AGENT_CONFIG["code_agent"]
        super().__init__(
            name=agent_config["name"],
            description=agent_config["description"],
            system_prompt=agent_config["system_prompt"],
            tools=agent_config["tools"],
            model=model
        )
    
    def _register_tools(self):
        """Register code tools"""
        self.register_tool("execute_code", execute_code)
        self.register_tool("analyze_code", analyze_code)
        self.register_tool("explain_code", explain_code)
        self.register_tool("debug_code", debug_code)
        self.register_tool("plot_data", plot_data)
        self.register_tool("plot_histogram", plot_histogram)
    
    def _get_tool_definitions_anthropic(self) -> list:
        """Get tool definitions for Anthropic API"""
        return [
            {
                "name": "execute_code",
                "description": "Execute Python code and return the output. Use for calculations, data processing, and running algorithms.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "code": {
                            "type": "string",
                            "description": "Python code to execute. Can include imports, function definitions, and expressions."
                        },
                        "language": {
                            "type": "string",
                            "description": "Programming language (currently only 'python' supported)",
                            "default": "python"
                        }
                    },
                    "required": ["code"]
                }
            },
            {
                "name": "analyze_code",
                "description": "Analyze the structure of code and return information about functions, classes, imports, and complexity.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "code": {
                            "type": "string",
                            "description": "Python code to analyze"
                        },
                        "language": {
                            "type": "string",
                            "default": "python"
                        }
                    },
                    "required": ["code"]
                }
            },
            {
                "name": "debug_code",
                "description": "Debug code and provide suggestions for fixing issues.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "code": {
                            "type": "string",
                            "description": "Python code to debug"
                        },
                        "error_message": {
                            "type": "string",
                            "description": "Optional error message to help diagnose the issue"
                        }
                    },
                    "required": ["code"]
                }
            },
            {
                "name": "plot_data",
                "description": "Create a plot from x and y data points.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "x_data": {
                            "type": "array",
                            "description": "X-axis data values",
                            "items": {"type": "number"}
                        },
                        "y_data": {
                            "type": "array",
                            "description": "Y-axis data values",
                            "items": {"type": "number"}
                        },
                        "plot_type": {
                            "type": "string",
                            "description": "Type of plot: 'line', 'scatter', or 'bar'",
                            "default": "line"
                        },
                        "title": {
                            "type": "string",
                            "description": "Plot title"
                        }
                    },
                    "required": ["x_data", "y_data"]
                }
            }
        ]
    
    def run_code(self, code: str) -> str:
        """
        Execute Python code and return results
        
        Args:
            code: Python code to execute
            
        Returns:
            Execution results
        """
        return self.chat(f"Please execute this code and show me the results:\n\n```python\n{code}\n```")
    
    def debug(self, code: str, error: str = None) -> str:
        """
        Debug code with optional error message
        
        Args:
            code: Code with issues
            error: Error message if available
            
        Returns:
            Debugging suggestions and fixed code
        """
        prompt = f"Please debug this code:\n\n```python\n{code}\n```"
        if error:
            prompt += f"\n\nThe error was:\n```\n{error}\n```"
        return self.chat(prompt)
    
    def explain(self, code: str) -> str:
        """
        Explain what code does
        
        Args:
            code: Code to explain
            
        Returns:
            Explanation of the code
        """
        return self.chat(f"Please explain this code:\n\n```python\n{code}\n```")


# Convenience function to create a code agent
def create_code_agent(model: str = None) -> CodeAgent:
    """Create and return a CodeAgent instance"""
    return CodeAgent(model=model)