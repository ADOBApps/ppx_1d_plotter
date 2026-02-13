"""Analyze module logic for plot"""
import numpy as np
from typing import Dict, Any

class PP_X1DPlotterAnalyzer:
    """Analyze and plot the dat files"""

    def analyze(self, file_path: str, options: Dict[str, Any]) -> Dict[str, Any]:
        results = {} # Define the dictionary first
        
        name = options.get('name', 'TiO2')
        x_units = options.get('x_units', 'Bohr')
        y_units = options.get('y_units', 'Ry')
        c = options.get('c_axis', 3.041954852)
        
        # Unit conversion
        Ang2bohr = 1.88973
        c_axis_bohr = c * Ang2bohr
     
        try:
            # Load the potential values from the PP.X output
            v_z = np.loadtxt(file_path)
            z = np.linspace(0, c_axis_bohr, len(v_z))
            
            # This is what the UI (plugin_ui.py) and PlotWidget expect
            results['plot_data'] = {
                'format': '1D',
                'X': z.tolist(),
                'Y': v_z.tolist(),
                'name': name,
                'x_label': f'Z-distance ({x_units})',
                'y_label': f'Local Potential ({y_units})'
            }
            # Metadata for the results table
            results['Points'] = len(v_z)
            results['Z-Max'] = f"{c_axis_bohr:.4f} Bohr"
            
            return results

        except Exception as e:
            # Fallback for errors or demo
            results['error'] = str(e)
            results['plot_data'] = {
                'format': 'demo',
                'X': np.linspace(0, 10, 100).tolist(),
                'Y': np.sin(np.linspace(0, 10, 100)).tolist(),
                'name': 'Demo Sine Wave'
            }
            return results