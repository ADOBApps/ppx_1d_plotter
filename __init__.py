from pathlib import Path
from typing import Optional, Dict, Any
import logging

from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QMessageBox
from PySide6.QtGui import QIcon
from PySide6.QtCore import Qt, Signal, QObject

from plugins.libs.plugin_manager import PluginInfo

class PP_X1DPlotter(QObject):
    """Main plugin class"""
    
    # Signals for communication with the main app
    analysis_started = Signal(str)
    analysis_completed = Signal(dict)
    error_occurred = Signal(str)

    def __init__(self, plugin_info: PluginInfo):
        super().__init__() # INITIALIZE QObject
        self.plugin_info = plugin_info
        self.ui_widget = None
        self.icon = None
        
        # Load icon if available
        plugin_dir = Path(__file__).parent
        icon_path = plugin_dir / "icon.png"
        if icon_path.exists():
            self.icon = QIcon(str(icon_path))

    def initialize(self):
        """Initialize the plugin"""
        try:
            logging.info(f"Initializing {self.plugin_info.name} version: {self.plugin_info.version}")
            return True
        except Exception as e:
            logging.error(f"Failed to initialize plugin: {e}")
            return False

    def get_widget(self) -> Optional[QWidget]:
        """Get the main UI widget for this plugin"""
        if self.ui_widget is None:
            try:
                # Import and create UI widget
                from .plugin_ui import PP_X1DPlotterWidget
                self.ui_widget = PP_X1DPlotterWidget(self)
            except Exception as e:
                logging.error(f"Failed to initialize widget: {e}")
                return None
        return self.ui_widget
    
    def get_menu_action(self):
        """Get menu action for this plugin"""
        from PySide6.QtGui import QAction
        
        action = QAction(self.plugin_info.name, None)
        if self.icon:
            action.setIcon(self.icon)
        action.triggered.connect(self.open_analyzer)
        return action
    
    def open_analyzer(self):
        """Open the analyzer widget"""
        widget = self.get_widget()
        if widget:
            # Signal to main app to open in tab
            self.analysis_started.emit(self.plugin_info.name)
            return widget
        return None
    
    def analyze_file(self, file_path: str, options: Dict[str, Any] = None) -> Dict[str, Any]:
        """Analyze a charge density file"""
        try:
            from .analyzer import PP_X1DPlotterAnalyzer
            analyzer = PP_X1DPlotterAnalyzer()
            return analyzer.analyze(file_path, options or {})
        except Exception as e:
            self.error_occurred.emit(str(e))
            raise
    
    def cleanup(self):
        """Cleanup resources"""
        if self.ui_widget:
            self.ui_widget.deleteLater()
            self.ui_widget = None

# Plugin factory function (required by plugin manager)
Plugin = PP_X1DPlotter