import os
import tempfile
import sqlite3
import pandas as pd

class DatabaseManager:
    def __init__(self):
        self.temp_dir = tempfile.gettempdir()
    
    def create_database(self, dataframe):
        """Create SQLite database from DataFrame"""
        # Create temporary database file
        db_path = os.path.join(self.temp_dir, f"data_explorer_{os.urandom(8).hex()}.db")
        
        # Create connection and insert data
        conn = sqlite3.connect(db_path)
        
        try:
            # Use 'data' as table name for consistency
            dataframe.to_sql('data', conn, index=False, if_exists='replace')
            
            # Create indexes for better performance
            cursor = conn.cursor()
            for column in dataframe.columns:
                try:
                    cursor.execute(f'CREATE INDEX IF NOT EXISTS idx_{column} ON data({column})')
                except:
                    pass  # Skip if index creation fails
            
            conn.commit()
            return db_path
            
        except Exception as e:
            conn.close()
            if os.path.exists(db_path):
                os.remove(db_path)
            raise ValueError(f"Error creating database: {str(e)}")
        finally:
            conn.close()
    
    def cleanup_database(self, db_path):
        """Clean up temporary database file"""
        try:
            if os.path.exists(db_path):
                os.remove(db_path)
        except:
            pass  # Ignore cleanup errors