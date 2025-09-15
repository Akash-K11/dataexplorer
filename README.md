# Data Explorer - Natural Language Query Application

A Flask-based web application that allows users to upload CSV files and interact with data using natural language queries with intelligent conversational assistance.

## Setup Instructions

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure OpenAI API Key**
   - Edit the `.env` file
   - Set your OpenAI API key: `OPENAI_API_KEY=your_actual_api_key`

3. **Run the Application**
   ```bash
   python app.py
   ```

4. **Access the Application**
   - Open your browser and go to `http://localhost:5000`

## Usage

1. **Upload CSV File**
   - Click "Choose File" and select a CSV file (max 1MB)
   - Click "Upload" to process the file
   - System automatically analyzes CSV structure and generates description

2. **Conversational Query Interface**
   - Enter natural language queries in the text area
   - System engages in back-and-forth conversation for clarification
   - Examples:
     - "Show top 5 products by revenue"
     - "Display trends" (system will ask for clarification)
     - "What are the sales patterns?"

3. **Intelligent Responses**
   - System uses CSV context (schema + description) for better understanding
   - Provides conversational clarifications when queries are ambiguous
   - Maintains conversation history for context

4. **Smart Visualizations**
   - GPT-4o analyzes query, answer, and data context to select optimal chart type
   - Automatically determines appropriate columns for visualization
   - Supports bar charts, line charts, pie charts, scatter plots, and tables

5. **Export Results**
   - Download current query results as CSV files

## Key Features

- **Conversational AI**: GPT-4o powered back-and-forth conversation for query clarification
- **Context-Aware**: Uses CSV schema and AI-generated description for intelligent responses  
- **Smart Visualizations**: AI determines best chart type and parameters based on full context
- **SQL Generation**: Converts natural language to SQL queries automatically
- **Session Management**: Maintains conversation history and context
- **Real-time Processing**: Immediate feedback and clarification requests

## Architecture

### Core Components

- **CSVAnalyzer**: Uses GPT-4o to analyze uploaded CSV and generate schema + description
- **ConversationalAgent**: Handles conversational flow and query clarification using full CSV context
- **SQLQueryAgent**: Generates and executes SQL queries from natural language using OpenAI GPT-4o
- **VisualizationAgent**: Uses GPT-4o with query, answer, and CSV context to create optimal visualizations
- **Utilities**: CSV processing, database management, and export functionality

### Technology Stack

- **Backend**: Python Flask
- **AI Models**: OpenAI GPT-4o for all natural language processing
- **Database**: SQLite (temporary, in-memory session storage)
- **Visualizations**: Plotly for interactive charts
- **Frontend**: HTML/JavaScript with Bootstrap

## Supported Query Types

- Data exploration and filtering
- Aggregations and statistical analysis  
- Ranking and top/bottom queries
- Trend analysis over time
- Categorical comparisons
- Custom data insights

## File Structure

```
data_explorer/
├── app.py                 # Main Flask application
├── agents/
│   ├── conversational.py  # Conversational AI agent
│   ├── sql_agent.py      # SQL query generation
│   └── visualization.py  # Smart visualization creation
├── utils/
│   ├── csv_analyzer.py   # CSV analysis and description
│   ├── csv_handler.py    # CSV file processing
│   ├── db_manager.py     # Database operations
│   └── export_handler.py # Export functionality
├── templates/
│   └── index.html        # Web interface
├── static/
│   └── style.css         # Styling
├── requirements.txt      # Dependencies
├── .env                  # Environment variables
└── README.md            # This file
```