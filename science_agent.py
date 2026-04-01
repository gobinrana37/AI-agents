"""
Science Agent - Specialized agent for scientific reasoning and analysis
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.base_agent import BaseAgent
from tools.code_tools import execute_code
from tools.visualization_tools import plot_function, plot_data, plot_3d_function
import config


# Physical constants and conversion factors
PHYSICAL_CONSTANTS = {
    "speed_of_light": 299792458,  # m/s
    "planck_constant": 6.62607015e-34,  # J·s
    "gravitational_constant": 6.67430e-11,  # m³/(kg·s²)
    "avogadro_number": 6.02214076e23,  # mol⁻¹
    "boltzmann_constant": 1.380649e-23,  # J/K
    "electron_mass": 9.1093837015e-31,  # kg
    "proton_mass": 1.67262192369e-27,  # kg
    "electron_charge": 1.602176634e-19,  # C
    "vacuum_permittivity": 8.8541878128e-12,  # F/m
    "vacuum_permeability": 1.25663706212e-6,  # N/A²
}

UNIT_CONVERSIONS = {
    "length": {
        "m_to_km": 0.001,
        "km_to_m": 1000,
        "m_to_cm": 100,
        "cm_to_m": 0.01,
        "m_to_mm": 1000,
        "mm_to_m": 0.001,
        "m_to_mi": 0.000621371,
        "mi_to_m": 1609.34,
        "km_to_mi": 0.621371,
        "mi_to_km": 1.60934,
        "m_to_ft": 3.28084,
        "ft_to_m": 0.3048,
        "m_to_in": 39.3701,
        "in_to_m": 0.0254,
    },
    "mass": {
        "kg_to_g": 1000,
        "g_to_kg": 0.001,
        "kg_to_lb": 2.20462,
        "lb_to_kg": 0.453592,
        "kg_to_oz": 35.274,
        "oz_to_kg": 0.0283495,
    },
    "temperature": {
        "c_to_f": lambda c: c * 9/5 + 32,
        "f_to_c": lambda f: (f - 32) * 5/9,
        "c_to_k": lambda c: c + 273.15,
        "k_to_c": lambda k: k - 273.15,
        "f_to_k": lambda f: (f - 32) * 5/9 + 273.15,
        "k_to_f": lambda k: (k - 273.15) * 9/5 + 32,
    },
    "energy": {
        "j_to_kj": 0.001,
        "kj_to_j": 1000,
        "j_to_cal": 0.239006,
        "cal_to_j": 4.184,
        "j_to_ev": 6.242e18,
        "ev_to_j": 1.602e-19,
    },
    "pressure": {
        "pa_to_kpa": 0.001,
        "kpa_to_pa": 1000,
        "pa_to_atm": 9.86923e-6,
        "atm_to_pa": 101325,
        "pa_to_bar": 1e-5,
        "bar_to_pa": 1e5,
        "pa_to_psi": 0.000145038,
        "psi_to_pa": 6894.76,
    }
}


def unit_convert(value: float, from_unit: str, to_unit: str) -> dict:
    """
    Convert a value from one unit to another
    
    Args:
        value: Numeric value to convert
        from_unit: Source unit (e.g., 'm', 'kg', 'C', 'J')
        to_unit: Target unit (e.g., 'km', 'g', 'F', 'kJ')
        
    Returns:
        Dictionary with conversion result
    """
    from_unit = from_unit.lower().strip()
    to_unit = to_unit.lower().strip()
    
    # Find the conversion category
    for category, conversions in UNIT_CONVERSIONS.items():
        for key, factor in conversions.items():
            parts = key.split("_to_")
            if len(parts) == 2 and from_unit == parts[0] and to_unit == parts[1]:
                if callable(factor):
                    result = factor(value)
                else:
                    result = value * factor
                return {
                    "success": True,
                    "original_value": value,
                    "from_unit": from_unit,
                    "to_unit": to_unit,
                    "converted_value": result,
                    "category": category
                }
    
    return {
        "success": False,
        "original_value": value,
        "from_unit": from_unit,
        "to_unit": to_unit,
        "error": f"Conversion from '{from_unit}' to '{to_unit}' not supported",
        "supported_conversions": list(UNIT_CONVERSIONS.keys())
    }


def get_constant(name: str) -> dict:
    """
    Get a physical constant by name
    
    Args:
        name: Name of the constant (e.g., 'speed_of_light', 'planck_constant')
        
    Returns:
        Dictionary with constant value and info
    """
    name_lower = name.lower().replace(" ", "_")
    
    # Common aliases
    aliases = {
        "c": "speed_of_light",
        "h": "planck_constant",
        "g": "gravitational_constant",
        "na": "avogadro_number",
        "kb": "boltzmann_constant",
        "me": "electron_mass",
        "mp": "proton_mass",
        "e": "electron_charge",
        "epsilon_0": "vacuum_permittivity",
        "mu_0": "vacuum_permeability",
    }
    
    if name_lower in aliases:
        name_lower = aliases[name_lower]
    
    if name_lower in PHYSICAL_CONSTANTS:
        return {
            "success": True,
            "name": name_lower,
            "value": PHYSICAL_CONSTANTS[name_lower],
            "units": {
                "speed_of_light": "m/s",
                "planck_constant": "J·s",
                "gravitational_constant": "m³/(kg·s²)",
                "avogadro_number": "mol⁻¹",
                "boltzmann_constant": "J/K",
                "electron_mass": "kg",
                "proton_mass": "kg",
                "electron_charge": "C",
                "vacuum_permittivity": "F/m",
                "vacuum_permeability": "N/A²",
            }.get(name_lower, "unknown")
        }
    
    return {
        "success": False,
        "error": f"Constant '{name}' not found",
        "available_constants": list(PHYSICAL_CONSTANTS.keys())
    }


class ScienceAgent(BaseAgent):
    """
    Specialized agent for scientific reasoning and analysis.
    
    Capabilities:
    - Physics problem solving
    - Chemistry calculations
    - Unit conversions
    - Scientific data analysis
    - Visualization of scientific concepts
    """
    
    def __init__(self, model: str = None):
        agent_config = config.AGENT_CONFIG["science_agent"]
        super().__init__(
            name=agent_config["name"],
            description=agent_config["description"],
            system_prompt=agent_config["system_prompt"],
            tools=agent_config["tools"],
            model=model
        )
    
    def _register_tools(self):
        """Register scientific tools"""
        self.register_tool("unit_convert", unit_convert)
        self.register_tool("get_constant", get_constant)
        self.register_tool("execute_code", execute_code)
        self.register_tool("plot_function", plot_function)
        self.register_tool("plot_data", plot_data)
        self.register_tool("plot_3d_function", plot_3d_function)
    
    def _get_tool_definitions_anthropic(self) -> list:
        """Get tool definitions for Anthropic API"""
        return [
            {
                "name": "unit_convert",
                "description": "Convert a value from one unit to another. Supports length, mass, temperature, energy, and pressure conversions.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "value": {
                            "type": "number",
                            "description": "The numeric value to convert"
                        },
                        "from_unit": {
                            "type": "string",
                            "description": "Source unit (e.g., 'm', 'kg', 'C', 'J', 'Pa')"
                        },
                        "to_unit": {
                            "type": "string",
                            "description": "Target unit (e.g., 'km', 'g', 'F', 'kJ', 'atm')"
                        }
                    },
                    "required": ["value", "from_unit", "to_unit"]
                }
            },
            {
                "name": "get_constant",
                "description": "Get the value of a physical constant by name.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "name": {
                            "type": "string",
                            "description": "Name of constant: 'speed_of_light', 'planck_constant', 'gravitational_constant', 'avogadro_number', 'boltzmann_constant', 'electron_mass', 'proton_mass', 'electron_charge'"
                        }
                    },
                    "required": ["name"]
                }
            },
            {
                "name": "execute_code",
                "description": "Execute Python code for scientific calculations. Use numpy, scipy, and other scientific libraries.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "code": {
                            "type": "string",
                            "description": "Python code for scientific computation"
                        }
                    },
                    "required": ["code"]
                }
            },
            {
                "name": "plot_function",
                "description": "Plot a mathematical function for visualization.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "expression": {
                            "type": "string",
                            "description": "Function to plot, e.g., 'sin(x)' or 'x**2'"
                        },
                        "x_range": {
                            "type": "array",
                            "description": "X-axis range [min, max]",
                            "items": {"type": "number"}
                        }
                    },
                    "required": ["expression"]
                }
            }
        ]
    
    def solve(self, problem: str) -> str:
        """
        Solve a scientific problem
        
        Args:
            problem: Scientific problem description
            
        Returns:
            Solution with explanation
        """
        return self.chat(problem)
    
    def convert(self, value: float, from_unit: str, to_unit: str) -> str:
        """
        Convert units
        
        Args:
            value: Value to convert
            from_unit: Source unit
            to_unit: Target unit
            
        Returns:
            Conversion result
        """
        return self.chat(f"Convert {value} {from_unit} to {to_unit}")


# Convenience function to create a science agent
def create_science_agent(model: str = None) -> ScienceAgent:
    """Create and return a ScienceAgent instance"""
    return ScienceAgent(model=model)