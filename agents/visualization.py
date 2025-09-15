import os
import pandas as pd
import plotly.express as px
from openai import OpenAI

class VisualizationAgent:
    def __init__(self):
        self.client = OpenAI()
    
    def create_visualization(self, dataframe, query, answer, csv_analysis):
        """Create visualization based on query, answer, and CSV context"""
        if dataframe.empty:
            return "<p>No data to visualize</p>"
        
        # Get visualization recommendation from GPT-4o
        viz_config = self._get_visualization_config(dataframe, query, answer, csv_analysis)
        
        try:
            if viz_config['type'] == 'bar':
                return self._create_bar_chart(dataframe, viz_config)
            elif viz_config['type'] == 'line':
                return self._create_line_chart(dataframe, viz_config)
            elif viz_config['type'] == 'pie':
                return self._create_pie_chart(dataframe, viz_config)
            elif viz_config['type'] == 'scatter':
                return self._create_scatter_plot(dataframe, viz_config)
            else:
                return self._create_table(dataframe)
        except Exception as e:
            return self._create_table(dataframe)
    
    def _get_visualization_config(self, dataframe, query, answer, csv_analysis):
        """Get visualization configuration from GPT-4o"""
        columns_info = []
        for col in dataframe.columns:
            dtype = str(dataframe[col].dtype)
            unique_count = dataframe[col].nunique()
            columns_info.append(f"{col}: {dtype} ({unique_count} unique)")
        
        system_prompt = f"""You are a data visualization expert. Based on the query, answer, and data context, determine the best visualization.

Dataset Context: {csv_analysis['description']}

Available columns in result: {', '.join(columns_info)}
Result has {len(dataframe)} rows.

Respond with JSON:
{{
  "type": "bar|line|pie|scatter|table",
  "x_column": "column name for x-axis",
  "y_column": "column name for y-axis", 
  "title": "chart title",
  "reasoning": "why this visualization"
}}

Rules:
- bar: categorical comparisons, rankings
- line: trends over time/sequence
- pie: parts of whole (max 10 categories)
- scatter: relationships between numeric variables
- table: detailed data, complex results"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Query: {query}\nAnswer: {answer}\nColumns: {columns_info}"}
        ]
        
        response = self.client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            temperature=0.3
        )
        
        try:
            import json
            return json.loads(response.choices[0].message.content)
        except:
            return {'type': 'table'}
    
    def _create_bar_chart(self, dataframe, config):
        fig = px.bar(dataframe, 
                    x=config.get('x_column', dataframe.columns[0]), 
                    y=config.get('y_column', dataframe.columns[1]),
                    title=config.get('title', 'Bar Chart'))
        return fig.to_html(include_plotlyjs='cdn')
    
    def _create_line_chart(self, dataframe, config):
        fig = px.line(dataframe,
                     x=config.get('x_column', dataframe.columns[0]),
                     y=config.get('y_column', dataframe.columns[1]),
                     title=config.get('title', 'Line Chart'))
        return fig.to_html(include_plotlyjs='cdn')
    
    def _create_pie_chart(self, dataframe, config):
        fig = px.pie(dataframe,
                    names=config.get('x_column', dataframe.columns[0]),
                    values=config.get('y_column', dataframe.columns[1]),
                    title=config.get('title', 'Pie Chart'))
        return fig.to_html(include_plotlyjs='cdn')
    
    def _create_scatter_plot(self, dataframe, config):
        fig = px.scatter(dataframe,
                        x=config.get('x_column', dataframe.columns[0]),
                        y=config.get('y_column', dataframe.columns[1]),
                        title=config.get('title', 'Scatter Plot'))
        return fig.to_html(include_plotlyjs='cdn')
    
    def _create_table(self, dataframe):
        return dataframe.head(100).to_html(
            classes='table table-striped table-bordered',
            table_id='result-table',
            escape=False,
            index=False
        )