import os
import tempfile
import pandas as pd

class ExportHandler:
    def __init__(self):
        self.temp_dir = tempfile.gettempdir()
    
    def export_to_csv(self, dataframe):
        """Export DataFrame to CSV file"""
        if dataframe is None or dataframe.empty:
            raise ValueError("No data to export")
        
        # Create temporary file
        file_path = os.path.join(self.temp_dir, f"export_{os.urandom(8).hex()}.csv")
        
        try:
            dataframe.to_csv(file_path, index=False)
            return file_path
        except Exception as e:
            raise ValueError(f"Error exporting data: {str(e)}")