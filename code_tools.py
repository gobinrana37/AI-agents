"""
Code Execution Tools for STEM Agent Framework
"""
import subprocess
import sys
import json
import traceback
import ast
import re
from typing import Dict, Any, List, Optional
import tempfile
import os
from io import StringIO
import contextlib
import config


class CodeExecutor:
    """Safe code execution environment"""
    
    def __init__(self, timeout: int = None):
        self.timeout = timeout or config.CODE_EXECUTION_TIMEOUT
        self.allowed_modules = {
            # Standard library
            "math", "random", "statistics", "itertools", "collections",
            "datetime", "re", "json", "csv", "io", "string", "fractions",
            "decimal", "functools", "operator", "copy", "heapq", "bisect",
            # Scientific computing
            "numpy", "scipy", "sympy", "pandas", "matplotlib", "plotly",
            # Utilities
            "typing", "dataclasses", "enum"
        }
        self.blocked_modules = {
            "os", "subprocess", "sys", "importlib", "socket", "requests",
            "urllib", "http", "ftplib", "smtplib", "telnetlib", "poplib",
            "imaplib", "nntplib", "popen2"
        }
    
    def validate_code(self, code: str) -> Dict[str, Any]:
        """
        Validate code for safety
        
        Args:
            code: Python code to validate
            
        Returns:
            Dictionary with validation result
        """
        issues = []
        
        # Parse AST
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            return {"valid": False, "issues": [f"Syntax error: {str(e)}"]}
        
        # Check for blocked operations
        for node in ast.walk(tree):
            # Check imports
            if isinstance(node, ast.Import):
                for alias in node.names:
                    module_name = alias.name.split('.')[0]
                    if module_name in self.blocked_modules:
                        issues.append(f"Blocked import: {alias.name}")
            
            if isinstance(node, ast.ImportFrom):
                if node.module:
                    module_name = node.module.split('.')[0]
                    if module_name in self.blocked_modules:
                        issues.append(f"Blocked import from: {node.module}")
            
            # Check for dangerous function calls
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    if node.func.id in ["eval", "exec", "compile", "open"]:
                        issues.append(f"Blocked function: {node.func.id}")
            
            # Check for attribute access that could be dangerous
            if isinstance(node, ast.Attribute):
                if node.attr in ["system", "popen", "spawn", "fork", "exec"]:
                    issues.append(f"Blocked attribute access: {node.attr}")
        
        return {"valid": len(issues) == 0, "issues": issues}
    
    def execute_python(
        self,
        code: str,
        timeout: int = None,
        capture_output: bool = True
    ) -> Dict[str, Any]:
        """
        Execute Python code safely
        
        Args:
            code: Python code to execute
            timeout: Execution timeout in seconds
            capture_output: Whether to capture stdout/stderr
            
        Returns:
            Dictionary with execution results
        """
        # Validate code first
        validation = self.validate_code(code)
        if not validation["valid"]:
            return {
                "success": False,
                "error": "Code validation failed",
                "issues": validation["issues"],
                "output": None,
                "return_value": None
            }
        
        timeout = timeout or self.timeout
        
        # Create a restricted namespace
        safe_builtins = {
            'abs': abs, 'all': all, 'any': any, 'bool': bool,
            'chr': chr, 'complex': complex, 'dict': dict, 'enumerate': enumerate,
            'filter': filter, 'float': float, 'format': format, 'frozenset': frozenset,
            'hex': hex, 'int': int, 'isinstance': isinstance, 'issubclass': issubclass,
            'iter': iter, 'len': len, 'list': list, 'map': map, 'max': max,
            'min': min, 'next': next, 'oct': oct, 'ord': ord, 'pow': pow,
            'print': print, 'range': range, 'repr': repr, 'reversed': reversed,
            'round': round, 'set': set, 'slice': slice, 'sorted': sorted,
            'str': str, 'sum': sum, 'tuple': tuple, 'type': type, 'zip': zip,
            'True': True, 'False': False, 'None': None
        }
        
        namespace = {
            "__builtins__": safe_builtins,
            "result": None
        }
        
        # Add allowed modules
        for module_name in self.allowed_modules:
            try:
                namespace[module_name] = __import__(module_name)
            except ImportError:
                pass
        
        # Common aliases
        if "numpy" in namespace:
            namespace["np"] = namespace["numpy"]
        if "pandas" in namespace:
            namespace["pd"] = namespace["pandas"]
        if "matplotlib" in namespace:
            namespace["plt"] = namespace["matplotlib"].pyplot
        if "scipy" in namespace:
            namespace["sp"] = namespace["scipy"]
        
        # Capture output
        stdout_capture = StringIO()
        stderr_capture = StringIO()
        
        try:
            with contextlib.redirect_stdout(stdout_capture), \
                 contextlib.redirect_stderr(stderr_capture):
                
                # Execute code
                exec_result = {}
                exec(compile(code, '<string>', 'exec'), namespace, exec_result)
                
                # Get the result if assigned
                result = namespace.get("result", exec_result.get("result"))
            
            output = stdout_capture.getvalue()
            errors = stderr_capture.getvalue()
            
            return {
                "success": True,
                "output": output,
                "errors": errors if errors else None,
                "return_value": result,
                "variables": {k: str(v) for k, v in namespace.items() 
                            if not k.startswith('_') and k not in safe_builtins}
            }
            
        except Exception as e:
            return {
                "success": False,
                "output": stdout_capture.getvalue(),
                "error": f"{type(e).__name__}: {str(e)}",
                "traceback": traceback.format_exc()
            }
    
    def analyze_code(self, code: str) -> Dict[str, Any]:
        """
        Analyze Python code structure
        
        Args:
            code: Python code to analyze
            
        Returns:
            Dictionary with code analysis
        """
        try:
            tree = ast.parse(code)
            
            analysis = {
                "functions": [],
                "classes": [],
                "imports": [],
                "variables": [],
                "complexity": 0
            }
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    analysis["functions"].append({
                        "name": node.name,
                        "args": [arg.arg for arg in node.args.args],
                        "lineno": node.lineno
                    })
                    analysis["complexity"] += 1
                
                elif isinstance(node, ast.ClassDef):
                    methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
                    analysis["classes"].append({
                        "name": node.name,
                        "methods": methods,
                        "lineno": node.lineno
                    })
                    analysis["complexity"] += 2
                
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        analysis["imports"].append(alias.name)
                
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        for alias in node.names:
                            analysis["imports"].append(f"{node.module}.{alias.name}")
                
                elif isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            analysis["variables"].append(target.id)
            
            analysis["success"] = True
            return analysis
            
        except SyntaxError as e:
            return {
                "success": False,
                "error": f"Syntax error at line {e.lineno}: {e.msg}"
            }
    
    def format_code(self, code: str) -> Dict[str, Any]:
        """
        Format Python code using basic rules
        
        Args:
            code: Python code to format
            
        Returns:
            Dictionary with formatted code
        """
        try:
            # Parse and unparse to normalize
            tree = ast.parse(code)
            formatted = ast.unparse(tree)
            
            return {
                "success": True,
                "original": code,
                "formatted": formatted
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


class CodeTools:
    """Collection of code-related tools"""
    
    def __init__(self):
        self.executor = CodeExecutor()
    
    def execute_code(self, code: str, language: str = "python") -> Dict[str, Any]:
        """
        Execute code in specified language
        
        Args:
            code: Code to execute
            language: Programming language (currently only Python supported)
            
        Returns:
            Dictionary with execution results
        """
        if language.lower() != "python":
            return {
                "success": False,
                "error": f"Language '{language}' not supported. Only Python is supported."
            }
        
        return self.executor.execute_python(code)
    
    def analyze_code(self, code: str, language: str = "python") -> Dict[str, Any]:
        """
        Analyze code structure
        
        Args:
            code: Code to analyze
            language: Programming language
            
        Returns:
            Dictionary with analysis results
        """
        if language.lower() != "python":
            return {
                "success": False,
                "error": f"Language '{language}' not supported."
            }
        
        return self.executor.analyze_code(code)
    
    def explain_code(self, code: str) -> Dict[str, Any]:
        """
        Generate explanation of code
        
        Args:
            code: Python code to explain
            
        Returns:
            Dictionary with code explanation
        """
        analysis = self.executor.analyze_code(code)
        
        if not analysis.get("success"):
            return analysis
        
        explanation = {
            "success": True,
            "summary": "",
            "components": []
        }
        
        # Build explanation from analysis
        if analysis["imports"]:
            explanation["components"].append({
                "type": "imports",
                "description": f"Imports: {', '.join(analysis['imports'])}"
            })
        
        if analysis["functions"]:
            func_names = [f['name'] for f in analysis['functions']]
            explanation["components"].append({
                "type": "functions",
                "description": f"Functions defined: {', '.join(func_names)}",
                "details": analysis["functions"]
            })
        
        if analysis["classes"]:
            class_names = [c['name'] for c in analysis['classes']]
            explanation["components"].append({
                "type": "classes",
                "description": f"Classes defined: {', '.join(class_names)}",
                "details": analysis["classes"]
            })
        
        explanation["complexity_score"] = analysis["complexity"]
        
        return explanation
    
    def debug_code(self, code: str, error_message: str = None) -> Dict[str, Any]:
        """
        Analyze code for potential bugs
        
        Args:
            code: Python code to debug
            error_message: Optional error message to help diagnose
            
        Returns:
            Dictionary with debugging suggestions
        """
        result = {
            "success": True,
            "issues": [],
            "suggestions": []
        }
        
        # Analyze code
        analysis = self.executor.analyze_code(code)
        
        if not analysis.get("success"):
            result["issues"].append({
                "type": "syntax_error",
                "message": analysis.get("error", "Unknown syntax error")
            })
            return result
        
        # Check for common issues
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Check for common mistakes
            if '==' in line and '=' in line.replace('==', ''):
                if not line.strip().startswith('#'):
                    # Check for assignment in conditions (potential bug)
                    pass  # This could be intentional
            
            # Check for undefined variables
            if 'print' in line and '(' in line and ')' in line:
                pass  # Valid print statement
        
        # If there's an error message, parse it for clues
        if error_message:
            result["error_analyzed"] = error_message
            
            # Common error patterns
            if "NameError" in error_message:
                result["suggestions"].append({
                    "type": "NameError",
                    "message": "A variable or function is used before being defined",
                    "recommendation": "Check that all variables are defined before use"
                })
            elif "TypeError" in error_message:
                result["suggestions"].append({
                    "type": "TypeError",
                    "message": "An operation was performed on an inappropriate type",
                    "recommendation": "Check variable types and ensure compatibility"
                })
            elif "IndexError" in error_message:
                result["suggestions"].append({
                    "type": "IndexError",
                    "message": "An index is out of range",
                    "recommendation": "Check array/list bounds"
                })
        
        return result


# Tool functions for agent registration
def execute_code(code: str, language: str = "python"):
    """Execute Python code and return results"""
    tools = CodeTools()
    return tools.execute_code(code, language)

def analyze_code(code: str, language: str = "python"):
    """Analyze code structure and return details"""
    tools = CodeTools()
    return tools.analyze_code(code, language)

def explain_code(code: str):
    """Explain what a piece of code does"""
    tools = CodeTools()
    return tools.explain_code(code)

def debug_code(code: str, error_message: str = None):
    """Debug code and provide suggestions"""
    tools = CodeTools()
    return tools.debug_code(code, error_message)