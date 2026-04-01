"""
Basic Usage Examples for STEM Agent Framework
Run this script to see the agents in action.
"""
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import the agents
from agents import MathAgent, CodeAgent, ScienceAgent


def demo_without_api():
    """Demo the tools without requiring an API key"""
    print("=" * 60)
    print("STEM Agent Framework - Tool Demo (No API Required)")
    print("=" * 60)
    
    # --- Math Tools Demo ---
    print("\n📐 MATH TOOLS DEMO")
    print("-" * 40)
    
    from tools.math_tools import solve_equation, differentiate, integrate, calculate
    
    # Solve equation
    print("\n1. Solving x² - 5x + 6 = 0")
    result = solve_equation("x**2 - 5*x + 6 = 0")
    print(f"   Solutions: {result['solutions']}")
    print(f"   Numeric: {result['solutions_numeric']}")
    
    # Derivative
    print("\n2. Finding derivative of sin(x²)")
    result = differentiate("sin(x**2)", variable="x")
    print(f"   Derivative: {result['derivative']}")
    print(f"   LaTeX: {result['derivative_latex']}")
    
    # Integral
    print("\n3. Computing integral of x³ from 0 to 5")
    result = integrate("x**3", variable="x", limits=(0, 5))
    print(f"   Result: {result['result']}")
    print(f"   LaTeX: {result['result_latex']}")
    
    # Calculate
    print("\n4. Calculating 2^10 + sqrt(144)")
    result = calculate("2**10 + sqrt(144)")
    print(f"   Result: {result['result']}")
    
    # --- Code Tools Demo ---
    print("\n\n💻 CODE TOOLS DEMO")
    print("-" * 40)
    
    from tools.code_tools import execute_code, analyze_code
    
    # Execute code
    print("\n1. Executing Python code:")
    code = """
import numpy as np

# Generate random data
data = np.random.randn(100)

# Calculate statistics
print(f"Mean: {data.mean():.4f}")
print(f"Std:  {data.std():.4f}")
print(f"Min:  {data.min():.4f}")
print(f"Max:  {data.max():.4f}")

result = data.mean()
"""
    exec_result = execute_code(code)
    print(f"   Output:\n{exec_result.get('output', 'No output')}")
    print(f"   Success: {exec_result['success']}")
    
    # Analyze code
    print("\n2. Analyzing code structure:")
    sample_code = """
def fibonacci(n):
    '''Generate Fibonacci sequence'''
    if n <= 0:
        return []
    elif n == 1:
        return [0]
    
    seq = [0, 1]
    while len(seq) < n:
        seq.append(seq[-1] + seq[-2])
    return seq

class Calculator:
    def add(self, a, b):
        return a + b
    
    def multiply(self, a, b):
        return a * b
"""
    analysis = analyze_code(sample_code)
    print(f"   Functions: {[f['name'] for f in analysis['functions']]}")
    print(f"   Classes: {[c['name'] for c in analysis['classes']]}")
    print(f"   Complexity score: {analysis['complexity']}")
    
    # --- Science Tools Demo ---
    print("\n\n🔬 SCIENCE TOOLS DEMO")
    print("-" * 40)
    
    from agents.science_agent import unit_convert, get_constant
    
    # Unit conversion
    print("\n1. Converting 100 km to miles:")
    result = unit_convert(100, "km", "mi")
    print(f"   {result['original_value']} {result['from_unit']} = {result['converted_value']:.4f} {result['to_unit']}")
    
    print("\n2. Converting 25°C to Fahrenheit:")
    result = unit_convert(25, "c", "f")
    print(f"   {result['original_value']}°C = {result['converted_value']:.1f}°F")
    
    # Physical constants
    print("\n3. Getting physical constants:")
    for const_name in ["speed_of_light", "planck_constant", "avogadro_number"]:
        result = get_constant(const_name)
        print(f"   {result['name']}: {result['value']} {result['units']}")
    
    # --- Visualization Demo ---
    print("\n\n📊 VISUALIZATION DEMO")
    print("-" * 40)
    
    from tools.visualization_tools import plot_function
    
    print("\n1. Generating plot of sin(x):")
    result = plot_function("sin(x)", x_range=(-6.28, 6.28), title="Plot of sin(x)")
    if result['success']:
        print(f"   Plot generated successfully!")
        print(f"   (Base64 data: {len(result['plot'])} characters)")
    else:
        print(f"   Error: {result.get('error')}")
    
    print("\n" + "=" * 60)
    print("Demo complete! To use with AI agents, set your API key:")
    print("  export ANTHROPIC_API_KEY=your_key_here")
    print("  streamlit run app.py")
    print("=" * 60)


def demo_with_api():
    """Demo with actual AI agents (requires API key)"""
    print("=" * 60)
    print("STEM Agent Framework - Full Agent Demo")
    print("=" * 60)
    
    # Check for API key
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("\n⚠️  No ANTHROPIC_API_KEY found in environment.")
        print("Please set your API key:")
        print("  export ANTHROPIC_API_KEY=your_key_here")
        return
    
    # Math Agent Demo
    print("\n📐 MATH AGENT")
    print("-" * 40)
    try:
        math_agent = MathAgent()
        
        problems = [
            "Solve the equation x² - 4x + 3 = 0",
            "Find the derivative of x³ sin(x)",
        ]
        
        for problem in problems:
            print(f"\nQ: {problem}")
            response = math_agent.chat(problem)
            print(f"A: {response[:200]}...")
            math_agent.clear_history()
            
    except Exception as e:
        print(f"Error: {e}")
    
    # Code Agent Demo
    print("\n\n💻 CODE AGENT")
    print("-" * 40)
    try:
        code_agent = CodeAgent()
        
        response = code_agent.run_code("""
# Calculate first 10 Fibonacci numbers
def fib(n):
    a, b = 0, 1
    for _ in range(n):
        yield a
        a, b = b, a + b

print(list(fib(10)))
""")
        print(f"A: {response[:200]}...")
        
    except Exception as e:
        print(f"Error: {e}")
    
    # Science Agent Demo
    print("\n\n🔬 SCIENCE AGENT")
    print("-" * 40)
    try:
        science_agent = ScienceAgent()
        
        response = science_agent.convert(100, "km", "mi")
        print(f"A: {response[:200]}...")
        
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="STEM Agent Framework Demo")
    parser.add_argument("--api", action="store_true", help="Run with API (requires key)")
    args = parser.parse_args()
    
    if args.api:
        demo_with_api()
    else:
        demo_without_api()