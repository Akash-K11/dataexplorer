import os
import pandas as pd
from openai import OpenAI

class CSVAnalyzer:
    def __init__(self):
        self.client = OpenAI()
    
    def analyze_csv(self, dataframe):
        """Analyze CSV and generate schema and description"""
        # Generate schema
        schema = []
        for col in dataframe.columns:
            dtype = str(dataframe[col].dtype)
            unique_count = dataframe[col].nunique()
            null_count = dataframe[col].isnull().sum()
            sample_values = dataframe[col].dropna().head(3).tolist()
            
            schema.append({
                'column': col,
                'type': dtype,
                'unique_values': unique_count,
                'null_count': null_count,
                'sample_values': sample_values
            })
        
        # Generate description using GPT-4o
        schema_text = "\n".join([
            f"- {s['column']}: {s['type']} ({s['unique_values']} unique, {s['null_count']} nulls) - samples: {s['sample_values']}"
            for s in schema
        ])
        
        messages = [
            {"role": "system", "content": "You are a data analyst. Analyze the CSV schema and provide a concise description of what this dataset contains, its purpose, and key insights about the data structure."},
            {"role": "user", "content": f"Dataset has {len(dataframe)} rows and {len(dataframe.columns)} columns.\n\nSchema:\n{schema_text}"}
        ]
        
        response = self.client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            temperature=0.3
        )
        
        description = response.choices[0].message.content
        
        return {
            'schema': schema,
            'description': description,
            'row_count': len(dataframe),
            'column_count': len(dataframe.columns)
        }