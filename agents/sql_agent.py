import os
import pandas as pd
from langchain_community.utilities import SQLDatabase
from openai import OpenAI

class SQLQueryAgent:
    def __init__(self, db_path):
        self.db = SQLDatabase.from_uri(f"sqlite:///{db_path}")
        self.client = OpenAI()
    
    def execute_query(self, natural_language_query):
        """Execute natural language query by generating SQL"""
        try:
            # Generate SQL query
            sql_query = self._generate_sql_query(natural_language_query)
            
            # Execute SQL query
            df = pd.read_sql_query(sql_query, self.db._engine)
            
            # Generate answer
            answer = self._generate_answer(natural_language_query, df)
            
            return {
                'answer': answer,
                'dataframe': df,
                'error': None
            }
            
        except Exception as e:
            return {
                'answer': None,
                'dataframe': pd.DataFrame(),
                'error': str(e)
            }
    
    def _generate_sql_query(self, natural_language_query):
        """Generate SQL query from natural language"""
        # Get table schema
        table_info = self.db.get_table_info()
        
        system_prompt = f"""You are a SQL expert. Convert natural language queries to SQL for SQLite.

Table schema:
{table_info}

Rules:
- Use SELECT statements only
- Table name is 'data'
- Use proper SQLite syntax
- Limit results to 100 rows
- Return only the SQL query, no explanations or formatting

Example: "top 5 products by revenue" -> SELECT * FROM data ORDER BY revenue DESC LIMIT 5"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": natural_language_query}
        ]
        
        response = self.client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            temperature=0.1
        )
        
        sql_query = response.choices[0].message.content.strip()
        
        # Clean up SQL query
        if sql_query.startswith('```'):
            lines = sql_query.split('\n')
            sql_query = '\n'.join([line for line in lines if not line.startswith('```')])
        
        return sql_query.strip()
    
    def _generate_answer(self, query, dataframe):
        """Generate natural language answer"""
        if dataframe.empty:
            return "No results found for your query."
        
        return f"Found {len(dataframe)} results for your query: {query}"