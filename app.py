import os
import tempfile
from flask import Flask, render_template, request, jsonify, session, send_file
from dotenv import load_dotenv
import pandas as pd
from agents.conversational import ConversationalAgent
from agents.sql_agent import SQLQueryAgent
from agents.visualization import VisualizationAgent
from utils.csv_handler import CSVHandler
from utils.db_manager import DatabaseManager
from utils.export_handler import ExportHandler
from utils.csv_analyzer import CSVAnalyzer

load_dotenv()

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# In-memory storage
sessions_data = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_csv():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    try:
        # Process CSV
        csv_handler = CSVHandler()
        df = csv_handler.process_file(file)
        
        # Create database
        db_manager = DatabaseManager()
        db_path = db_manager.create_database(df)
        
        # Analyze CSV
        csv_analyzer = CSVAnalyzer()
        csv_analysis = csv_analyzer.analyze_csv(df)
        
        # Store in session
        session_id = session.get('session_id', os.urandom(16).hex())
        session['session_id'] = session_id
        
        sessions_data[session_id] = {
            'db_path': db_path,
            'dataframe': df,
            'csv_analysis': csv_analysis,
            'conversation_history': [],
            'current_result': None
        }
        
        # Get preview
        preview = df.head().to_html(classes='table table-striped', table_id='preview-table')
        
        return jsonify({
            'success': True,
            'preview': preview,
            'columns': list(df.columns),
            'rows': len(df)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/query', methods=['POST'])
def process_query():
    session_id = session.get('session_id')
    if not session_id or session_id not in sessions_data:
        return jsonify({'error': 'No data uploaded'}), 400
    
    query = request.json.get('query', '').strip()
    if not query:
        return jsonify({'error': 'Empty query'}), 400
    
    try:
        session_data = sessions_data[session_id]
        
        # Process query with conversational agent
        conv_agent = ConversationalAgent()
        conv_result = conv_agent.process_query(query, session_data['csv_analysis'], session_data['conversation_history'])
        
        if conv_result['needs_clarification']:
            return jsonify({
                'needs_clarification': True,
                'response': conv_result['response'],
                'suggestions': conv_result.get('suggestions', []),
                'original_query': query
            })
        
        # Execute SQL query
        sql_agent = SQLQueryAgent(session_data['db_path'])
        result = sql_agent.execute_query(conv_result['executable_query'])
        
        if result['error']:
            return jsonify({'error': result['error']}), 500
        
        # Generate visualization
        viz_agent = VisualizationAgent()
        chart_html = viz_agent.create_visualization(result['dataframe'], conv_result['executable_query'], result['answer'], session_data['csv_analysis'])
        
        # Store result
        session_data['current_result'] = result['dataframe']
        session_data['conversation_history'] = conv_agent.conversation_history
        
        return jsonify({
            'success': True,
            'answer': result['answer'],
            'chart': chart_html,
            'explanation': conv_result['response']
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/clarify', methods=['POST'])
def clarify_query():
    session_id = session.get('session_id')
    if not session_id or session_id not in sessions_data:
        return jsonify({'error': 'No data uploaded'}), 400
    
    original_query = request.json.get('original_query')
    selected_option = request.json.get('selected_option')
    
    if not original_query or not selected_option:
        return jsonify({'error': 'Missing parameters'}), 400
    
    try:
        session_data = sessions_data[session_id]
        
        # Execute with clarified query
        sql_agent = SQLQueryAgent(session_data['db_path'])
        result = sql_agent.execute_query(selected_option)
        
        if result['error']:
            return jsonify({'error': result['error']}), 500
        
        # Generate visualization
        viz_agent = VisualizationAgent()
        chart_html = viz_agent.create_visualization(result['dataframe'], selected_option, result['answer'], session_data['csv_analysis'])
        
        # Store result
        session_data['current_result'] = result['dataframe']
        
        return jsonify({
            'success': True,
            'answer': result['answer'],
            'chart': chart_html,
            'explanation': f"Executed: {selected_option}"
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/export')
def export_data():
    session_id = session.get('session_id')
    if not session_id or session_id not in sessions_data:
        return jsonify({'error': 'No data to export'}), 400
    
    session_data = sessions_data[session_id]
    if session_data['current_result'] is None:
        return jsonify({'error': 'No query results to export'}), 400
    
    try:
        export_handler = ExportHandler()
        file_path = export_handler.export_to_csv(session_data['current_result'])
        return send_file(file_path, as_attachment=True, download_name='query_results.csv')
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)