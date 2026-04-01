"""
Visualization Tools for STEM Agent Framework
"""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
import io
import base64
from typing import Dict, Any, List, Optional, Tuple, Union
import json
import config

# Try to import plotly for interactive plots
try:
    import plotly.graph_objects as go
    import plotly.express as px
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False


class VisualizationTools:
    """Tools for creating visualizations"""
    
    def __init__(self):
        self.dpi = config.PLOT_DPI
        self.max_points = config.MAX_PLOT_POINTS
    
    def _fig_to_base64(self, fig: Figure) -> str:
        """Convert matplotlib figure to base64 string"""
        canvas = FigureCanvasAgg(fig)
        buf = io.BytesIO()
        canvas.print_png(buf)
        buf.seek(0)
        return base64.b64encode(buf.read()).decode('utf-8')
    
    def plot_function(
        self,
        expression: str,
        x_range: Tuple[float, float] = (-10, 10),
        num_points: int = 1000,
        title: str = None,
        xlabel: str = "x",
        ylabel: str = "y",
        grid: bool = True
    ) -> Dict[str, Any]:
        """
        Plot a mathematical function
        
        Args:
            expression: Mathematical expression as string (e.g., "x**2", "sin(x)")
            x_range: Tuple of (min, max) for x-axis
            num_points: Number of points to plot
            title: Plot title
            xlabel: X-axis label
            ylabel: Y-axis label
            grid: Whether to show grid
            
        Returns:
            Dictionary with base64 encoded plot
        """
        try:
            # Limit points
            num_points = min(num_points, self.max_points)
            
            # Create x values
            x = np.linspace(x_range[0], x_range[1], num_points)
            
            # Evaluate expression
            # Safe evaluation using numpy
            safe_dict = {
                'x': x,
                'sin': np.sin, 'cos': np.cos, 'tan': np.tan,
                'exp': np.exp, 'log': np.log, 'log10': np.log10,
                'sqrt': np.sqrt, 'abs': np.abs,
                'pi': np.pi, 'e': np.e,
                'arcsin': np.arcsin, 'arccos': np.arccos, 'arctan': np.arctan,
                'sinh': np.sinh, 'cosh': np.cosh, 'tanh': np.tanh
            }
            
            y = eval(expression, {"__builtins__": {}}, safe_dict)
            
            # Create plot
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.plot(x, y, 'b-', linewidth=2, label=f'y = {expression}')
            
            ax.set_xlabel(xlabel)
            ax.set_ylabel(ylabel)
            ax.set_title(title or f'Plot of y = {expression}')
            ax.grid(grid)
            ax.legend()
            
            # Add zero lines
            ax.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
            ax.axvline(x=0, color='k', linestyle='-', linewidth=0.5)
            
            plt.tight_layout()
            
            # Convert to base64
            plot_base64 = self._fig_to_base64(fig)
            plt.close(fig)
            
            return {
                "success": True,
                "plot": plot_base64,
                "expression": expression,
                "x_range": x_range,
                "num_points": num_points
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def plot_functions(
        self,
        expressions: List[str],
        x_range: Tuple[float, float] = (-10, 10),
        num_points: int = 1000,
        title: str = None,
        xlabel: str = "x",
        ylabel: str = "y",
        legend: bool = True
    ) -> Dict[str, Any]:
        """
        Plot multiple functions on the same axes
        
        Args:
            expressions: List of mathematical expressions
            x_range: Tuple of (min, max) for x-axis
            num_points: Number of points to plot
            title: Plot title
            xlabel: X-axis label
            ylabel: Y-axis label
            legend: Whether to show legend
            
        Returns:
            Dictionary with base64 encoded plot
        """
        try:
            num_points = min(num_points, self.max_points)
            x = np.linspace(x_range[0], x_range[1], num_points)
            
            safe_dict = {
                'x': x,
                'sin': np.sin, 'cos': np.cos, 'tan': np.tan,
                'exp': np.exp, 'log': np.log, 'log10': np.log10,
                'sqrt': np.sqrt, 'abs': np.abs,
                'pi': np.pi, 'e': np.e,
                'arcsin': np.arcsin, 'arccos': np.arccos, 'arctan': np.arctan,
                'sinh': np.sinh, 'cosh': np.cosh, 'tanh': np.tanh
            }
            
            fig, ax = plt.subplots(figsize=(10, 6))
            
            colors = plt.cm.tab10(np.linspace(0, 1, len(expressions)))
            
            for i, expr in enumerate(expressions):
                y = eval(expr, {"__builtins__": {}}, safe_dict)
                ax.plot(x, y, color=colors[i], linewidth=2, label=f'y = {expr}')
            
            ax.set_xlabel(xlabel)
            ax.set_ylabel(ylabel)
            ax.set_title(title or 'Function Plots')
            ax.grid(True)
            
            if legend:
                ax.legend()
            
            ax.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
            ax.axvline(x=0, color='k', linestyle='-', linewidth=0.5)
            
            plt.tight_layout()
            
            plot_base64 = self._fig_to_base64(fig)
            plt.close(fig)
            
            return {
                "success": True,
                "plot": plot_base64,
                "expressions": expressions,
                "x_range": x_range
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def plot_3d_function(
        self,
        expression: str,
        x_range: Tuple[float, float] = (-5, 5),
        y_range: Tuple[float, float] = (-5, 5),
        num_points: int = 50,
        title: str = None
    ) -> Dict[str, Any]:
        """
        Create a 3D surface plot
        
        Args:
            expression: Mathematical expression in x and y
            x_range: Tuple of (min, max) for x-axis
            y_range: Tuple of (min, max) for y-axis
            num_points: Number of points in each direction
            title: Plot title
            
        Returns:
            Dictionary with base64 encoded plot
        """
        try:
            num_points = min(num_points, 100)  # Limit for 3D
            
            x = np.linspace(x_range[0], x_range[1], num_points)
            y = np.linspace(y_range[0], y_range[1], num_points)
            X, Y = np.meshgrid(x, y)
            
            safe_dict = {
                'x': X, 'y': Y,
                'sin': np.sin, 'cos': np.cos, 'tan': np.tan,
                'exp': np.exp, 'log': np.log, 'log10': np.log10,
                'sqrt': np.sqrt, 'abs': np.abs,
                'pi': np.pi, 'e': np.e
            }
            
            Z = eval(expression, {"__builtins__": {}}, safe_dict)
            
            fig = plt.figure(figsize=(10, 8))
            ax = fig.add_subplot(111, projection='3d')
            
            surf = ax.plot_surface(X, Y, Z, cmap='viridis', edgecolor='none')
            fig.colorbar(surf, ax=ax, shrink=0.5, aspect=5)
            
            ax.set_xlabel('x')
            ax.set_ylabel('y')
            ax.set_zlabel('z')
            ax.set_title(title or f'z = {expression}')
            
            plt.tight_layout()
            
            plot_base64 = self._fig_to_base64(fig)
            plt.close(fig)
            
            return {
                "success": True,
                "plot": plot_base64,
                "expression": expression
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def plot_data(
        self,
        x_data: List[float],
        y_data: List[float],
        plot_type: str = "line",
        title: str = None,
        xlabel: str = "x",
        ylabel: str = "y",
        color: str = "blue",
        markers: bool = True
    ) -> Dict[str, Any]:
        """
        Plot data points
        
        Args:
            x_data: X-axis data
            y_data: Y-axis data
            plot_type: "line", "scatter", or "bar"
            title: Plot title
            xlabel: X-axis label
            ylabel: Y-axis label
            color: Plot color
            markers: Whether to show markers for line plots
            
        Returns:
            Dictionary with base64 encoded plot
        """
        try:
            fig, ax = plt.subplots(figsize=(10, 6))
            
            if plot_type == "line":
                ax.plot(x_data, y_data, color=color, linewidth=2, 
                       marker='o' if markers else None)
            elif plot_type == "scatter":
                ax.scatter(x_data, y_data, color=color, s=50)
            elif plot_type == "bar":
                ax.bar(x_data, y_data, color=color)
            else:
                ax.plot(x_data, y_data, color=color, linewidth=2)
            
            ax.set_xlabel(xlabel)
            ax.set_ylabel(ylabel)
            ax.set_title(title or 'Data Plot')
            ax.grid(True)
            
            plt.tight_layout()
            
            plot_base64 = self._fig_to_base64(fig)
            plt.close(fig)
            
            return {
                "success": True,
                "plot": plot_base64,
                "plot_type": plot_type,
                "num_points": len(x_data)
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def plot_histogram(
        self,
        data: List[float],
        bins: int = 10,
        title: str = None,
        xlabel: str = "Value",
        ylabel: str = "Frequency",
        color: str = "steelblue"
    ) -> Dict[str, Any]:
        """
        Create a histogram
        
        Args:
            data: Data values
            bins: Number of bins
            title: Plot title
            xlabel: X-axis label
            ylabel: Y-axis label
            color: Bar color
            
        Returns:
            Dictionary with base64 encoded plot
        """
        try:
            fig, ax = plt.subplots(figsize=(10, 6))
            
            ax.hist(data, bins=bins, color=color, edgecolor='white', alpha=0.7)
            
            ax.set_xlabel(xlabel)
            ax.set_ylabel(ylabel)
            ax.set_title(title or 'Histogram')
            ax.grid(True, alpha=0.3)
            
            plt.tight_layout()
            
            plot_base64 = self._fig_to_base64(fig)
            plt.close(fig)
            
            return {
                "success": True,
                "plot": plot_base64,
                "bins": bins,
                "num_data_points": len(data)
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def plot_pie(
        self,
        values: List[float],
        labels: List[str],
        title: str = None,
        colors: List[str] = None
    ) -> Dict[str, Any]:
        """
        Create a pie chart
        
        Args:
            values: Slice values
            labels: Slice labels
            title: Plot title
            colors: List of colors for slices
            
        Returns:
            Dictionary with base64 encoded plot
        """
        try:
            fig, ax = plt.subplots(figsize=(8, 8))
            
            if colors is None:
                colors = plt.cm.Set3(np.linspace(0, 1, len(values)))
            
            ax.pie(values, labels=labels, colors=colors, autopct='%1.1f%%',
                  startangle=90)
            
            ax.set_title(title or 'Pie Chart')
            
            plt.tight_layout()
            
            plot_base64 = self._fig_to_base64(fig)
            plt.close(fig)
            
            return {
                "success": True,
                "plot": plot_base64,
                "num_slices": len(values)
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def plot_parametric(
        self,
        x_expr: str,
        y_expr: str,
        t_range: Tuple[float, float] = (0, 2*np.pi),
        num_points: int = 1000,
        title: str = None
    ) -> Dict[str, Any]:
        """
        Plot a parametric curve
        
        Args:
            x_expr: Expression for x in terms of t
            y_expr: Expression for y in terms of t
            t_range: Range of parameter t
            num_points: Number of points
            title: Plot title
            
        Returns:
            Dictionary with base64 encoded plot
        """
        try:
            num_points = min(num_points, self.max_points)
            t = np.linspace(t_range[0], t_range[1], num_points)
            
            safe_dict = {
                't': t,
                'sin': np.sin, 'cos': np.cos, 'tan': np.tan,
                'exp': np.exp, 'log': np.log,
                'sqrt': np.sqrt, 'abs': np.abs,
                'pi': np.pi, 'e': np.e
            }
            
            x = eval(x_expr, {"__builtins__": {}}, safe_dict)
            y = eval(y_expr, {"__builtins__": {}}, safe_dict)
            
            fig, ax = plt.subplots(figsize=(10, 10))
            
            ax.plot(x, y, 'b-', linewidth=2)
            ax.set_xlabel('x')
            ax.set_ylabel('y')
            ax.set_title(title or f'Parametric: x = {x_expr}, y = {y_expr}')
            ax.grid(True)
            ax.set_aspect('equal')
            
            plt.tight_layout()
            
            plot_base64 = self._fig_to_base64(fig)
            plt.close(fig)
            
            return {
                "success": True,
                "plot": plot_base64,
                "x_expression": x_expr,
                "y_expression": y_expr
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def plot_vector_field(
        self,
        u_expr: str,
        v_expr: str,
        x_range: Tuple[float, float] = (-5, 5),
        y_range: Tuple[float, float] = (-5, 5),
        density: int = 20,
        title: str = None
    ) -> Dict[str, Any]:
        """
        Plot a 2D vector field
        
        Args:
            u_expr: Expression for x-component of vector
            v_expr: Expression for y-component of vector
            x_range: Range for x-axis
            y_range: Range for y-axis
            density: Number of arrows in each direction
            title: Plot title
            
        Returns:
            Dictionary with base64 encoded plot
        """
        try:
            x = np.linspace(x_range[0], x_range[1], density)
            y = np.linspace(y_range[0], y_range[1], density)
            X, Y = np.meshgrid(x, y)
            
            safe_dict = {
                'x': X, 'y': Y,
                'sin': np.sin, 'cos': np.cos,
                'exp': np.exp, 'log': np.log,
                'sqrt': np.sqrt, 'abs': np.abs,
                'pi': np.pi, 'e': np.e
            }
            
            U = eval(u_expr, {"__builtins__": {}}, safe_dict)
            V = eval(v_expr, {"__builtins__": {}}, safe_dict)
            
            # Normalize for better visualization
            magnitude = np.sqrt(U**2 + V**2)
            U_norm = U / (magnitude + 1e-10)
            V_norm = V / (magnitude + 1e-10)
            
            fig, ax = plt.subplots(figsize=(10, 8))
            
            ax.quiver(X, Y, U_norm, V_norm, magnitude, cmap='viridis')
            ax.set_xlabel('x')
            ax.set_ylabel('y')
            ax.set_title(title or f'Vector Field: F = ({u_expr}, {v_expr})')
            ax.grid(True, alpha=0.3)
            
            plt.tight_layout()
            
            plot_base64 = self._fig_to_base64(fig)
            plt.close(fig)
            
            return {
                "success": True,
                "plot": plot_base64,
                "u_expression": u_expr,
                "v_expression": v_expr
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def create_subplot(
        self,
        plots: List[Dict[str, Any]],
        rows: int = None,
        cols: int = None,
        title: str = None
    ) -> Dict[str, Any]:
        """
        Create a figure with multiple subplots
        
        Args:
            plots: List of plot specifications
            rows: Number of rows (auto if None)
            cols: Number of columns (auto if None)
            title: Overall title
            
        Returns:
            Dictionary with base64 encoded plot
        """
        try:
            n_plots = len(plots)
            
            if rows is None and cols is None:
                cols = min(n_plots, 3)
                rows = (n_plots + cols - 1) // cols
            elif rows is None:
                rows = (n_plots + cols - 1) // cols
            elif cols is None:
                cols = (n_plots + rows - 1) // rows
            
            fig, axes = plt.subplots(rows, cols, figsize=(5*cols, 4*rows))
            
            if n_plots == 1:
                axes = [[axes]]
            elif rows == 1:
                axes = [axes]
            elif cols == 1:
                axes = [[ax] for ax in axes]
            
            for idx, plot_spec in enumerate(plots):
                row = idx // cols
                col = idx % cols
                ax = axes[row][col]
                
                plot_type = plot_spec.get("type", "line")
                x = plot_spec.get("x", list(range(len(plot_spec.get("y", [])))))
                y = plot_spec.get("y", [])
                
                if plot_type == "line":
                    ax.plot(x, y)
                elif plot_type == "scatter":
                    ax.scatter(x, y)
                elif plot_type == "bar":
                    ax.bar(x, y)
                
                ax.set_title(plot_spec.get("title", f"Plot {idx+1}"))
                ax.set_xlabel(plot_spec.get("xlabel", "x"))
                ax.set_ylabel(plot_spec.get("ylabel", "y"))
                ax.grid(True)
            
            # Hide empty subplots
            for idx in range(n_plots, rows * cols):
                row = idx // cols
                col = idx % cols
                axes[row][col].set_visible(False)
            
            if title:
                fig.suptitle(title, fontsize=14)
            
            plt.tight_layout()
            
            plot_base64 = self._fig_to_base64(fig)
            plt.close(fig)
            
            return {
                "success": True,
                "plot": plot_base64,
                "num_subplots": n_plots
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}


# Tool functions for agent registration
def plot_function(expression: str, x_range: tuple = (-10, 10), num_points: int = 1000,
                  title: str = None, xlabel: str = "x", ylabel: str = "y"):
    """Plot a mathematical function"""
    tools = VisualizationTools()
    return tools.plot_function(expression, x_range, num_points, title, xlabel, ylabel)

def plot_functions(expressions: list, x_range: tuple = (-10, 10), num_points: int = 1000,
                   title: str = None):
    """Plot multiple functions on the same axes"""
    tools = VisualizationTools()
    return tools.plot_functions(expressions, x_range, num_points, title)

def plot_3d_function(expression: str, x_range: tuple = (-5, 5), y_range: tuple = (-5, 5),
                     num_points: int = 50, title: str = None):
    """Create a 3D surface plot"""
    tools = VisualizationTools()
    return tools.plot_3d_function(expression, x_range, y_range, num_points, title)

def plot_data(x_data: list, y_data: list, plot_type: str = "line",
              title: str = None, xlabel: str = "x", ylabel: str = "y"):
    """Plot data points"""
    tools = VisualizationTools()
    return tools.plot_data(x_data, y_data, plot_type, title, xlabel, ylabel)

def plot_histogram(data: list, bins: int = 10, title: str = None):
    """Create a histogram"""
    tools = VisualizationTools()
    return tools.plot_histogram(data, bins, title)

def plot_pie(values: list, labels: list, title: str = None):
    """Create a pie chart"""
    tools = VisualizationTools()
    return tools.plot_pie(values, labels, title)

def plot_parametric(x_expr: str, y_expr: str, t_range: tuple = (0, 6.28), num_points: int = 1000):
    """Plot a parametric curve"""
    tools = VisualizationTools()
    return tools.plot_parametric(x_expr, y_expr, t_range, num_points)

def plot_vector_field(u_expr: str, v_expr: str, x_range: tuple = (-5, 5), y_range: tuple = (-5, 5)):
    """Plot a 2D vector field"""
    tools = VisualizationTools()
    return tools.plot_vector_field(u_expr, v_expr, x_range, y_range)