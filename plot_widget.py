"""
Plotting widget for Potential Profiles (1D)
"""

import numpy as np
from PySide6.QtWidgets import QWidget, QVBoxLayout
from PySide6.QtCore import Qt
import matplotlib
matplotlib.use('Qt5Agg')
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure


class PlotWidget(QWidget):
    """Widget for displaying scientific plots from Quantum Espresso results"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Initialize Matplotlib Figure
        self.figure = Figure(figsize=(8, 6), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        self.toolbar = NavigationToolbar(self.canvas, self)
        
        layout = QVBoxLayout()
        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas)
        self.setLayout(layout)
        
        self.ax = None
        self.current_plot = None

    def update_plot(self, plot_data: dict, colormap: str = 'viridis'):
        """
        Updates the canvas. 
        Supports 1D line plots (X, Y) and 2D contour plots (X, Y, Z).
        """
        # 1. Clear the figure to reset axes and colorbars
        self.figure.clf() 
        self.ax = self.figure.add_subplot(111)
        
        # --- CASE A: 2D Contour Plot (e.g., Charge Density Slice) ---
        if 'X' in plot_data and 'Y' in plot_data:
            X, Y = np.array(plot_data['X']), np.array(plot_data['Y'])
            
            # Use the specific style from your analyzer (crimson line)
            self.ax.plot(X, Y, color='crimson', lw=2, label=plot_data.get('name', 'Data'))
            
            self.ax.set_xlabel(plot_data.get('x_label', 'Distance (Bohr)'))
            self.ax.set_ylabel(plot_data.get('y_label', 'Potential (Ry)'))
            self.ax.set_title(f"Planar Average: {plot_data.get('name', 'TiO2')}")
            self.ax.grid(True, linestyle='--', alpha=0.6)
            
            # Optional: Mark the potential minima (nuclei positions)
            if plot_data.get('mark_minima', False):
                min_idx = np.argmin(Y)
                self.ax.annotate('Nucleus', xy=(X[min_idx], Y[min_idx]), 
                                 xytext=(X[min_idx]+0.5, Y[min_idx]+2),
                                 arrowprops=dict(facecolor='black', shrink=0.05))

        else:
            self.ax.text(0.5, 0.5, "Unsupported Data Format\nCheck X, Y, (Z) keys", 
                         ha='center', va='center')

        self.figure.tight_layout()
        self.canvas.draw()
    
    def save_plot(self, file_path: str):
        """Saves the current visualization to disk"""
        self.figure.savefig(file_path, dpi=300)

    def clear_plot(self):
        """Resets the widget"""
        self.figure.clf()
        self.canvas.draw()