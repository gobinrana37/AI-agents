"""
Tools module for STEM Agent Framework
"""
from .math_tools import (
    MathTools,
    solve_equation,
    differentiate,
    integrate,
    compute_limit,
    series_expansion,
    simplify_expr,
    evaluate_expr,
    solve_system,
    calculate
)

from .code_tools import (
    CodeExecutor,
    CodeTools,
    execute_code,
    analyze_code,
    explain_code,
    debug_code
)

from .visualization_tools import (
    VisualizationTools,
    plot_function,
    plot_functions,
    plot_3d_function,
    plot_data,
    plot_histogram,
    plot_pie,
    plot_parametric,
    plot_vector_field
)

__all__ = [
    # Math tools
    "MathTools", "solve_equation", "differentiate", "integrate",
    "compute_limit", "series_expansion", "simplify_expr",
    "evaluate_expr", "solve_system", "calculate",
    
    # Code tools
    "CodeExecutor", "CodeTools", "execute_code", "analyze_code",
    "explain_code", "debug_code",
    
    # Visualization tools
    "VisualizationTools", "plot_function", "plot_functions",
    "plot_3d_function", "plot_data", "plot_histogram", "plot_pie",
    "plot_parametric", "plot_vector_field"
]