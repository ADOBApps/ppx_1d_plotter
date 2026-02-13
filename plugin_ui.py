"""PP_X1DPlotter - Main UI Widget"""

from pathlib import Path
import logging
import numpy as np

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox,
    QPushButton, QLabel, QLineEdit, QFileDialog,
    QComboBox, QSpinBox, QDoubleSpinBox, QCheckBox,
    QTextEdit, QTableWidget, QTableWidgetItem,
    QSplitter, QProgressBar, QTabWidget, QGridLayout,
    QMessageBox
)
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt, Signal, Slot, QTimer
from .plot_widget import PlotWidget

class PP_X1DPlotterWidget(QWidget):
    """Main widget for analyze PP.X 1D plot files"""

    analysis_requested = Signal(str, dict) # file_path, options

    def __init__(self, plugin_instance=None):
        super().__init__()
        self.plugin = plugin_instance
        self.current_file = None
        self.analysis_results = None

        self._setup_ui()
        self._connect_signals()

        # Set window icon if available
        if plugin_instance and plugin_instance.icon:
            self.setWindowIcon(plugin_instance.icon)
    
    def _setup_ui(self):
        """Setup the user interface"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        # Title bar
        title_layout = QHBoxLayout()
        title_label = QLabel("PP.X 1DPlotter")
        title_font = QFont("Arial", 16, QFont.Weight.Bold)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #2c3e50;")
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        
        # Status indicator
        self.status_indicator = QLabel("●")
        self.status_indicator.setStyleSheet("color: #e74c3c; font-size: 24px;")
        title_layout.addWidget(self.status_indicator)
        main_layout.addLayout(title_layout)
        
        # Splitter for main content
        splitter = QSplitter(Qt.Horizontal)
        
        # Left panel - Controls
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        
        # File selection
        file_group = self._create_file_group()
        left_layout.addWidget(file_group)
        
        # Analysis settings
        settings_group = self._create_settings_group()
        left_layout.addWidget(settings_group)
        
        # Actions
        actions_group = self._create_actions_group()
        left_layout.addWidget(actions_group)
        
        left_layout.addStretch()
        splitter.addWidget(left_panel)
        
        # Right panel - Results
        right_panel = QTabWidget()
        
        # Plot tab
        self.plot_widget = PlotWidget()
        right_panel.addTab(self.plot_widget, "Visualization")
        
        # Results tab
        results_tab = QWidget()
        results_layout = QVBoxLayout(results_tab)
        
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(2)
        self.results_table.setHorizontalHeaderLabels(["Property", "Value"])
        self.results_table.horizontalHeader().setStretchLastSection(True)
        results_layout.addWidget(self.results_table)
        
        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        self.results_text.setMaximumHeight(100)
        results_layout.addWidget(self.results_text)
        
        right_panel.addTab(results_tab, "Results")
        
        splitter.addWidget(right_panel)
        
        # Set splitter sizes
        splitter.setSizes([400, 600])
        main_layout.addWidget(splitter)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        main_layout.addWidget(self.progress_bar)
        
        # Status bar
        self.status_label = QLabel("Ready to analyze charge density files")
        self.status_label.setStyleSheet("color: #7f8c8d; font-style: italic;")
        main_layout.addWidget(self.status_label)
    
    def _create_file_group(self):
        """Create file selection group"""
        group = QGroupBox("File Selection")
        layout = QVBoxLayout()
        
        # File path
        path_layout = QHBoxLayout()
        path_layout.addWidget(QLabel("PP.X output File:"))
        
        self.file_path_edit = QLineEdit()
        self.file_path_edit.setPlaceholderText("Select a .xsf, or .dat file...")
        path_layout.addWidget(self.file_path_edit)
        
        self.browse_btn = QPushButton("Browse...")
        path_layout.addWidget(self.browse_btn)
        
        layout.addLayout(path_layout)
        
        # File info
        self.file_info_label = QLabel("No file selected")
        self.file_info_label.setStyleSheet("color: #95a5a6; font-size: 11px;")
        layout.addWidget(self.file_info_label)
        
        # Supported formats
        formats_label = QLabel("Supported: Xcrysden .xsf, .dat files")
        formats_label.setStyleSheet("color: #bdc3c7; font-size: 10px;")
        layout.addWidget(formats_label)
        
        group.setLayout(layout)
        return group
    
    def _create_settings_group(self):
        """Create analysis settings group"""
        group = QGroupBox("Analysis Settings")
        layout = QGridLayout()
        
        # Row 0
        layout.addWidget(QLabel("Distance units:"), 0, 0)
        self.x_units_combo = QComboBox()
        self.x_units_combo.addItems(["Borh", "Angstroms", "pm", "nm"])
        layout.addWidget(self.x_units_combo, 0, 1)
        
        # Row 1
        layout.addWidget(QLabel("Energy units:"), 1, 0)
        self.y_units_combo = QComboBox()
        self.y_units_combo.addItems(["eV", "Ry", "Ha", "atomic"])
        layout.addWidget(self.y_units_combo, 1, 1)
        
        # Row 2
        layout.addWidget(QLabel("C-value"), 2, 0)
        self.c_spin = QDoubleSpinBox()
        self.c_spin.setRange(0.1, 100.0)
        self.c_spin.setValue(1.0)
        self.c_spin.setSingleStep(0.1)
        layout.addWidget(self.c_spin, 2, 1)
        
        # Row 3
        layout.addWidget(QLabel("Name:"), 3, 0)
        self.name_text = QTextEdit()
        layout.addWidget(self.name_text, 3, 1)
        
        # Row 4
        layout.addWidget(QLabel("Output file name:"), 4, 0)
        self.output_text = QTextEdit()
        layout.addWidget(self.output_text, 4, 1)

        group.setLayout(layout)
        return group
    
    def _create_actions_group(self):
        """Create actions button group"""
        group = QGroupBox("Actions")
        layout = QVBoxLayout()
        
        # Analyze button
        self.analyze_btn = QPushButton("Analyze PP.X File")
        self.analyze_btn.setEnabled(False)
        self.analyze_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                font-weight: bold;
                padding: 10px;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        layout.addWidget(self.analyze_btn)
        
        # Export buttons
        button_layout = QHBoxLayout()
        
        self.export_btn = QPushButton("Export Results")
        self.export_btn.setEnabled(False)
        button_layout.addWidget(self.export_btn)
        
        self.save_plot_btn = QPushButton("Save Plot")
        self.save_plot_btn.setEnabled(False)
        button_layout.addWidget(self.save_plot_btn)

        self.clean_plot_btn = QPushButton("Clean Plot")
        self.clean_plot_btn.setEnabled(False)
        button_layout.addWidget(self.clean_plot_btn)
        
        layout.addLayout(button_layout)
        
        group.setLayout(layout)
        return group
    
    def _connect_signals(self):
        """Connect signals and slots"""
        self.browse_btn.clicked.connect(self._browse_file)
        self.file_path_edit.textChanged.connect(self._on_file_changed)
        self.analyze_btn.clicked.connect(self._analyze)
        self.export_btn.clicked.connect(self._export_results)
        self.save_plot_btn.clicked.connect(self._save_plot)
        # self.clean_plot_btn.clicked.connect(self.plot_widget.clear_plot)
        self.clean_plot_btn.clicked.connect(self._clean_plot)
        
        if self.plugin:
            self.plugin.analysis_completed.connect(self._on_analysis_completed)
            self.plugin.error_occurred.connect(self._on_error)
    
    def _browse_file(self):
        """Open file dialog"""
        file_filter = "Files (*.xsf *.dat);;All Files (*.*)"
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            "Select File", 
            "", 
            file_filter
        )
        
        if file_path:
            self.file_path_edit.setText(file_path)
    
    def _on_file_changed(self, text):
        """Handle file path change"""
        self.current_file = text if text else None
        self.analyze_btn.setEnabled(bool(self.current_file))
        
        if self.current_file:
            file_info = f"Selected: {Path(self.current_file).name}"
            self.file_info_label.setText(file_info)
            self.status_label.setText("Ready to analyze")
            self.status_indicator.setStyleSheet("color: #2ecc71; font-size: 24px;")
        else:
            self.file_info_label.setText("No file selected")
            self.status_label.setText("Select a file to begin")
            self.status_indicator.setStyleSheet("color: #e74c3c; font-size: 24px;")
    
    def _analyze(self):
        """Start analysis"""
        if not self.current_file:
            return
        
        options = {
            'x_units': self.x_units_combo.currentText(),
            'y_units': self.y_units_combo.currentText(),
            'c_axis': self.c_spin.value(),
            'name': self.name_text.toPlainText(),
            'output_name': self.output_text.toPlainText()
        }
        
        # Show progress
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Indeterminate
        self.status_label.setText("Analyzing charge density...")
        self.analyze_btn.setEnabled(False)
        
        # Emit signal or call directly
        if self.plugin:
            # Use plugin's analysis method
            QTimer.singleShot(100, lambda: self._run_analysis(options))
        else:
            # Demo mode
            logging.error("Cannot run analyze")
    
    def _run_analysis(self, options):
        """Run analysis through plugin"""
        try:
            results = self.plugin.analyze_file(self.current_file, options)
            self._on_analysis_completed(results)
        except Exception as e:
            self._on_error(str(e))
    
    @Slot(dict)
    def _on_analysis_completed(self, results):
        """Handle analysis completion"""
        self.analysis_results = results
        self.progress_bar.setVisible(False)
        self.analyze_btn.setEnabled(True)
        self.export_btn.setEnabled(True)
        self.save_plot_btn.setEnabled(True)
        self.clean_plot_btn.setEnabled(True)
        
        # Update status
        self.status_label.setText(f"Analysis complete")
        self.status_indicator.setStyleSheet("color: #2ecc71; font-size: 24px;")
        
        # Update results table
        self._update_results_table(results)
        
        # Update plot
        if 'plot_data' in results:
            self.plot_widget.update_plot(results['plot_data'])
        
        # Show success message
        QMessageBox.information(self, "Analysis Complete", 
                               "Analysis completed successfully!")
    
    @Slot(str)
    def _on_error(self, error_message):
        """Handle analysis error"""
        self.progress_bar.setVisible(False)
        self.analyze_btn.setEnabled(True)
        self.status_label.setText(f"Error: {error_message}")
        self.status_indicator.setStyleSheet("color: #e74c3c; font-size: 24px;")
        
        QMessageBox.critical(self, "Analysis Error", error_message)
    
    def _update_results_table(self, results):
        """Update results table with analysis data"""
        self.results_table.setRowCount(0)
        
        # Block signals to speed up bulk insertion
        self.results_table.blockSignals(True)
        
        row = 0
        for key, value in results.items():
            # 1. Skip the complex plot dictionary 
            if key == 'plot_data': 
                continue
            # 2. Safety check: Skip any large numpy arrays or lists that leaked out
            # This prevents the UI from freezing while stringifying 10,000 points 
            if isinstance(value, (list, np.ndarray)) and len(value) > 10:
                continue
                
            self.results_table.insertRow(row)
            self.results_table.setItem(row, 0, QTableWidgetItem(str(key)))
            self.results_table.setItem(row, 1, QTableWidgetItem(str(value)))
            row += 1
        self.results_table.blockSignals(False)
    
    def _export_results(self):
        """Export results to file"""
        if not self.analysis_results:
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Results", "", "Text Files (*.txt);;JSON Files (*.json)"
        )
        
        if file_path:
            # Simple export implementation
            with open(file_path, 'w') as f:
                for key, value in self.analysis_results.items():
                    if key != 'plot_data':
                        f.write(f"{key}: {value}\n")
            
            self.status_label.setText(f"Results exported to {Path(file_path).name}")
    
    def _save_plot(self):
        """Save current plot"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Plot", "", "PNG Files (*.png);;PDF Files (*.pdf)"
        )
        
        if file_path:
            self.plot_widget.save_plot(file_path)
            self.status_label.setText(f"Plot saved to {Path(file_path).name}")
    
    def _clean_plot(self):
        """Clean the current plot"""
        self.plot_widget.clear_plot()
        self.status_label.setText("Plot cleared")
        self.export_btn.setEnabled(False)
        self.save_plot_btn.setEnabled(False)
        self.clean_plot_btn.setEnabled(False)