"""
Mathematical Tools for STEM Agent Framework
"""
import sympy as sp
from sympy import (
    symbols, solve, diff, integrate, limit, series, simplify,
    expand, factor, latex, Symbol, Function, Eq, sin, cos, tan,
    exp, log, sqrt, pi, E, oo, I, Derivative, Integral
)
from sympy.parsing.latex import parse_latex
from sympy.plotting import plot, plot3d
import numpy as np
from typing import List, Dict, Any, Optional, Tuple, Union
import matplotlib.pyplot as plt
import io
import base64
import config


class MathTools:
    """Mathematical computation tools"""
    
    def __init__(self):
        self._symbol_cache = {}
    
    def get_symbol(self, name: str) -> Symbol:
        """Get or create a symbol"""
        if name not in self._symbol_cache:
            self._symbol_cache[name] = symbols(name)
        return self._symbol_cache[name]
    
    def solve_equation(
        self,
        equation: str,
        variable: str = "x",
        domain: str = "real"
    ) -> Dict[str, Any]:
        """
        Solve an equation symbolically
        
        Args:
            equation: Equation string (e.g., "x**2 - 4 = 0" or "x**2 - 4")
            variable: Variable to solve for
            domain: "real" for real solutions only, "complex" for all solutions
            
        Returns:
            Dictionary with solutions and step-by-step explanation
        """
        try:
            x = self.get_symbol(variable)
            
            # Parse equation
            if "=" in equation:
                left, right = equation.split("=")
                expr = sp.sympify(left.strip()) - sp.sympify(right.strip())
            else:
                expr = sp.sympify(equation)
            
            # Solve
            if domain == "real":
                solutions = solve(expr, x, domain=sp.S.Reals)
            else:
                solutions = solve(expr, x)
            
            # Format solutions
            solutions_list = [str(sol) for sol in solutions]
            solutions_numeric = []
            for sol in solutions:
                try:
                    solutions_numeric.append(float(sol.evalf()))
                except:
                    solutions_numeric.append(str(sol))
            
            return {
                "success": True,
                "equation": equation,
                "parsed": str(expr) + " = 0",
                "variable": variable,
                "solutions": solutions_list,
                "solutions_numeric": solutions_numeric,
                "num_solutions": len(solutions),
                "latex": latex(Eq(expr, 0)),
                "solution_latex": [latex(sol) for sol in solutions]
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def differentiate(
        self,
        expression: str,
        variable: str = "x",
        order: int = 1
    ) -> Dict[str, Any]:
        """
        Compute the derivative of an expression
        
        Args:
            expression: Mathematical expression
            variable: Variable to differentiate with respect to
            order: Order of derivative (1 for first derivative, etc.)
            
        Returns:
            Dictionary with derivative and steps
        """
        try:
            x = self.get_symbol(variable)
            expr = sp.sympify(expression)
            
            # Compute derivatives step by step
            steps = []
            current = expr
            for i in range(order):
                derivative = diff(current, x)
                steps.append({
                    "order": i + 1,
                    "input": str(current),
                    "output": str(derivative),
                    "latex": latex(derivative)
                })
                current = derivative
            
            return {
                "success": True,
                "original": str(expr),
                "original_latex": latex(expr),
                "derivative": str(current),
                "derivative_latex": latex(current),
                "order": order,
                "variable": variable,
                "steps": steps
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def integrate_expr(
        self,
        expression: str,
        variable: str = "x",
        limits: Optional[Tuple[float, float]] = None
    ) -> Dict[str, Any]:
        """
        Compute the integral of an expression
        
        Args:
            expression: Mathematical expression
            variable: Variable to integrate with respect to
            limits: Optional tuple (lower, upper) for definite integral
            
        Returns:
            Dictionary with integral and result
        """
        try:
            x = self.get_symbol(variable)
            expr = sp.sympify(expression)
            
            if limits:
                lower, upper = limits
                result = integrate(expr, (x, lower, upper))
                integral_type = "definite"
                integral_latex = latex(Integral(expr, (x, lower, upper)))
            else:
                result = integrate(expr, x)
                integral_type = "indefinite"
                integral_latex = latex(Integral(expr, x))
            
            return {
                "success": True,
                "original": str(expr),
                "original_latex": latex(expr),
                "integral_type": integral_type,
                "integral_latex": integral_latex,
                "result": str(result),
                "result_latex": latex(result),
                "variable": variable,
                "limits": limits
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def compute_limit(
        self,
        expression: str,
        variable: str = "x",
        approach: str = "0",
        direction: str = "+"
    ) -> Dict[str, Any]:
        """
        Compute the limit of an expression
        
        Args:
            expression: Mathematical expression
            variable: Variable name
            approach: Value the variable approaches
            direction: "+" for right limit, "-" for left limit, "both" for two-sided
            
        Returns:
            Dictionary with limit result
        """
        try:
            x = self.get_symbol(variable)
            expr = sp.sympify(expression)
            approach_val = sp.sympify(approach)
            
            if direction == "+":
                result = limit(expr, x, approach_val, "+")
            elif direction == "-":
                result = limit(expr, x, approach_val, "-")
            else:
                result = limit(expr, x, approach_val)
            
            return {
                "success": True,
                "expression": str(expr),
                "expression_latex": latex(expr),
                "variable": variable,
                "approaches": approach,
                "direction": direction,
                "limit": str(result),
                "limit_latex": latex(result)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def series_expansion(
        self,
        expression: str,
        variable: str = "x",
        point: str = "0",
        order: int = 5
    ) -> Dict[str, Any]:
        """
        Compute the series expansion of an expression
        
        Args:
            expression: Mathematical expression
            variable: Variable for expansion
            point: Point around which to expand
            order: Order of the expansion
            
        Returns:
            Dictionary with series expansion
        """
        try:
            x = self.get_symbol(variable)
            expr = sp.sympify(expression)
            point_val = sp.sympify(point)
            
            series_result = series(expr, x, point_val, order)
            
            return {
                "success": True,
                "expression": str(expr),
                "expression_latex": latex(expr),
                "point": point,
                "order": order,
                "series": str(series_result.removeO()),
                "series_latex": latex(series_result.removeO()),
                "with_order_term": str(series_result)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def simplify_expr(self, expression: str) -> Dict[str, Any]:
        """
        Simplify a mathematical expression
        
        Args:
            expression: Mathematical expression to simplify
            
        Returns:
            Dictionary with simplified expression
        """
        try:
            expr = sp.sympify(expression)
            simplified = simplify(expr)
            expanded = expand(expr)
            factored = factor(expr)
            
            return {
                "success": True,
                "original": str(expr),
                "original_latex": latex(expr),
                "simplified": str(simplified),
                "simplified_latex": latex(simplified),
                "expanded": str(expanded),
                "expanded_latex": latex(expanded),
                "factored": str(factored),
                "factored_latex": latex(factored)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def evaluate_expr(
        self,
        expression: str,
        substitutions: Dict[str, float] = None
    ) -> Dict[str, Any]:
        """
        Evaluate a mathematical expression with given values
        
        Args:
            expression: Mathematical expression
            substitutions: Dictionary of variable: value pairs
            
        Returns:
            Dictionary with evaluated result
        """
        try:
            expr = sp.sympify(expression)
            
            if substitutions:
                subs_dict = {self.get_symbol(k): v for k, v in substitutions.items()}
                result = expr.subs(subs_dict)
            else:
                result = expr
            
            numeric_result = float(result.evalf())
            
            return {
                "success": True,
                "expression": str(expr),
                "expression_latex": latex(expr),
                "substitutions": substitutions,
                "symbolic_result": str(result),
                "numeric_result": numeric_result
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def solve_system(
        self,
        equations: List[str],
        variables: List[str]
    ) -> Dict[str, Any]:
        """
        Solve a system of equations
        
        Args:
            equations: List of equation strings
            variables: List of variable names
            
        Returns:
            Dictionary with solutions
        """
        try:
            syms = [self.get_symbol(v) for v in variables]
            
            eqs = []
            for eq_str in equations:
                if "=" in eq_str:
                    left, right = eq_str.split("=")
                    eqs.append(Eq(sp.sympify(left.strip()), sp.sympify(right.strip())))
                else:
                    eqs.append(Eq(sp.sympify(eq_str), 0))
            
            solutions = solve(eqs, syms)
            
            return {
                "success": True,
                "equations": [str(eq) for eq in eqs],
                "equations_latex": [latex(eq) for eq in eqs],
                "variables": variables,
                "solutions": str(solutions),
                "solutions_dict": {str(k): str(v) for k, v in solutions.items()} if isinstance(solutions, dict) else str(solutions)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def calculate(self, expression: str) -> Dict[str, Any]:
        """
        Simple calculator function
        
        Args:
            expression: Mathematical expression to evaluate
            
        Returns:
            Dictionary with result
        """
        try:
            expr = sp.sympify(expression)
            result = float(expr.evalf())
            
            return {
                "success": True,
                "expression": expression,
                "result": result,
                "exact": str(expr)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def latex_to_sympy(self, latex_expr: str) -> Dict[str, Any]:
        """
        Convert LaTeX expression to SymPy
        
        Args:
            latex_expr: LaTeX formatted expression
            
        Returns:
            Dictionary with SymPy expression
        """
        try:
            expr = parse_latex(latex_expr)
            
            return {
                "success": True,
                "latex": latex_expr,
                "sympy": str(expr),
                "simplified": str(simplify(expr))
            }
        except Exception as e:
            return {"success": False, "error": str(e)}


# Create tool function references for agent registration
def solve_equation(equation: str, variable: str = "x", domain: str = "real"):
    """Solve an equation for a variable"""
    tools = MathTools()
    return tools.solve_equation(equation, variable, domain)

def differentiate(expression: str, variable: str = "x", order: int = 1):
    """Compute the derivative of an expression"""
    tools = MathTools()
    return tools.differentiate(expression, variable, order)

def integrate(expression: str, variable: str = "x", limits: tuple = None):
    """Compute the integral of an expression"""
    tools = MathTools()
    return tools.integrate_expr(expression, variable, limits)

def compute_limit(expression: str, variable: str = "x", approach: str = "0", direction: str = "+"):
    """Compute the limit of an expression"""
    tools = MathTools()
    return tools.compute_limit(expression, variable, approach, direction)

def series_expansion(expression: str, variable: str = "x", point: str = "0", order: int = 5):
    """Compute the series expansion"""
    tools = MathTools()
    return tools.series_expansion(expression, variable, point, order)

def simplify_expr(expression: str):
    """Simplify a mathematical expression"""
    tools = MathTools()
    return tools.simplify_expr(expression)

def evaluate_expr(expression: str, substitutions: dict = None):
    """Evaluate a mathematical expression"""
    tools = MathTools()
    return tools.evaluate_expr(expression, substitutions)

def solve_system(equations: list, variables: list):
    """Solve a system of equations"""
    tools = MathTools()
    return tools.solve_system(equations, variables)

def calculate(expression: str):
    """Simple calculator"""
    tools = MathTools()
    return tools.calculate(expression)