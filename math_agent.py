"""
Math Agent - Specialized agent for mathematical problem solving
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.base_agent import BaseAgent
from tools.math_tools import (
    solve_equation, differentiate, integrate, compute_limit,
    series_expansion, simplify_expr, evaluate_expr, solve_system, calculate
)
from tools.visualization_tools import plot_function, plot_functions, plot_3d_function
import config


class MathAgent(BaseAgent):
    """
    Specialized agent for mathematical reasoning and problem solving.
    
    Capabilities:
    - Solve equations (algebraic, differential, integral)
    - Perform symbolic computations
    - Generate step-by-step solutions
    - Create mathematical visualizations
    """
    
    def __init__(self, model: str = None):
        agent_config = config.AGENT_CONFIG["math_agent"]
        super().__init__(
            name=agent_config["name"],
            description=agent_config["description"],
            system_prompt=agent_config["system_prompt"],
            tools=agent_config["tools"],
            model=model
        )
    
    def _register_tools(self):
        """Register mathematical tools"""
        self.register_tool("solve_equation", solve_equation)
        self.register_tool("differentiate", differentiate)
        self.register_tool("integrate", integrate)
        self.register_tool("compute_limit", compute_limit)
        self.register_tool("series_expansion", series_expansion)
        self.register_tool("simplify_expr", simplify_expr)
        self.register_tool("evaluate_expr", evaluate_expr)
        self.register_tool("solve_system", solve_system)
        self.register_tool("calculate", calculate)
        self.register_tool("plot_function", plot_function)
        self.register_tool("plot_functions", plot_functions)
        self.register_tool("plot_3d_function", plot_3d_function)
    
    def _get_tool_definitions_anthropic(self) -> list:
        """Get tool definitions for Anthropic API"""
        return [
            {
                "name": "solve_equation",
                "description": "Solve a mathematical equation for a variable. Returns all solutions.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "equation": {
                            "type": "string",
                            "description": "The equation to solve, e.g., 'x**2 - 4 = 0' or 'x**2 - 4'"
                        },
                        "variable": {
                            "type": "string",
                            "description": "Variable to solve for",
                            "default": "x"
                        },
                        "domain": {
                            "type": "string",
                            "description": "Domain for solutions: 'real' or 'complex'",
                            "default": "real"
                        }
                    },
                    "required": ["equation"]
                }
            },
            {
                "name": "differentiate",
                "description": "Compute the derivative of a mathematical expression",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "expression": {
                            "type": "string",
                            "description": "Mathematical expression to differentiate, e.g., 'x**2 + sin(x)'"
                        },
                        "variable": {
                            "type": "string",
                            "description": "Variable to differentiate with respect to",
                            "default": "x"
                        },
                        "order": {
                            "type": "integer",
                            "description": "Order of derivative (1 for first derivative, 2 for second, etc.)",
                            "default": 1
                        }
                    },
                    "required": ["expression"]
                }
            },
            {
                "name": "integrate",
                "description": "Compute the integral of a mathematical expression",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "expression": {
                            "type": "string",
                            "description": "Mathematical expression to integrate, e.g., 'x**2'"
                        },
                        "variable": {
                            "type": "string",
                            "description": "Variable to integrate with respect to",
                            "default": "x"
                        },
                        "limits": {
                            "type": "array",
                            "description": "Optional [lower, upper] limits for definite integral",
                            "items": {"type": "number"}
                        }
                    },
                    "required": ["expression"]
                }
            },
            {
                "name": "compute_limit",
                "description": "Compute the limit of an expression as variable approaches a value",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "expression": {
                            "type": "string",
                            "description": "Mathematical expression, e.g., 'sin(x)/x'"
                        },
                        "variable": {
                            "type": "string",
                            "description": "Variable name",
                            "default": "x"
                        },
                        "approach": {
                            "type": "string",
                            "description": "Value the variable approaches",
                            "default": "0"
                        },
                        "direction": {
                            "type": "string",
                            "description": "Direction: '+' (right), '-' (left), or 'both'",
                            "default": "both"
                        }
                    },
                    "required": ["expression"]
                }
            },
            {
                "name": "plot_function",
                "description": "Plot a mathematical function and return as base64 image",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "expression": {
                            "type": "string",
                            "description": "Mathematical expression in x, e.g., 'sin(x)' or 'x**2'"
                        },
                        "x_range": {
                            "type": "array",
                            "description": "Range [min, max] for x-axis",
                            "items": {"type": "number"},
                            "default": [-10, 10]
                        },
                        "title": {
                            "type": "string",
                            "description": "Plot title"
                        }
                    },
                    "required": ["expression"]
                }
            },
            {
                "name": "calculate",
                "description": "Evaluate a mathematical expression numerically",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "expression": {
                            "type": "string",
                            "description": "Mathematical expression to evaluate, e.g., '2 + 2' or 'sin(pi/4)'"
                        }
                    },
                    "required": ["expression"]
                }
            }
        ]
    
    def solve(self, problem: str) -> str:
        """
        Solve a mathematical problem
        
        Args:
            problem: Mathematical problem description
            
        Returns:
            Solution with explanation
        """
        return self.chat(problem)


# Convenience function to create a math agent
def create_math_agent(model: str = None) -> MathAgent:
    """Create and return a MathAgent instance"""
    return MathAgent(model=model)