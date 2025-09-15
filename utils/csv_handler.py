import pandas as pd
import io

class CSVHandler:
    def __init__(self, max_size_mb=1):
        self.max_size_bytes = max_size_mb * 1024 * 1024
    
    def process_file(self, file):
        """Process uploaded CSV file and return DataFrame"""
        # Check file size
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Reset to beginning
        
        if file_size > self.max_size_bytes:
            raise ValueError(f"File size ({file_size / 1024 / 1024:.1f}MB) exceeds limit (1MB)")
        
        # Read CSV
        try:
            # Try different encodings
            content = file.read()
            
            # Try UTF-8 first
            try:
                df = pd.read_csv(io.StringIO(content.decode('utf-8')))
            except UnicodeDecodeError:
                # Try latin-1 as fallback
                df = pd.read_csv(io.StringIO(content.decode('latin-1')))
            
            if df.empty:
                raise ValueError("CSV file is empty")
            
            # Clean column names
            df.columns = df.columns.str.strip().str.replace(' ', '_').str.replace('[^a-zA-Z0-9_]', '', regex=True)
            
            # Handle missing values
            df = df.fillna('')
            
            return df
            
        except Exception as e:
            raise ValueError(f"Error processing CSV: {str(e)}")