import os
from openai import OpenAI

class ConversationalAgent:
    def __init__(self):
        self.client = OpenAI()
        self.conversation_history = []
    
    def process_query(self, query, csv_analysis, conversation_history=None):
        """Process user query and determine if clarification is needed"""
        if conversation_history:
            self.conversation_history = conversation_history
        
        system_prompt = f"""You are a conversational data analysis assistant. Your role is to have a back-and-forth conversation with users to clarify their data queries until they are specific enough to execute.

Dataset Context:
{csv_analysis['description']}

Schema:
{self._format_schema(csv_analysis['schema'])}

Your tasks:
1. If the query is clear and specific, return it as executable
2. If the query is vague, ask clarifying questions or provide specific options
3. Maintain conversation context and build on previous exchanges
4. Be conversational and helpful

Respond with JSON:
{{
  "needs_clarification": boolean,
  "response": "your conversational response to the user",
  "executable_query": "refined query if clear, null if needs clarification",
  "suggestions": ["specific option 1", "specific option 2"] // only if needs clarification
}}"""

        # Build conversation context
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add conversation history
        for msg in self.conversation_history:
            messages.append({"role": "user", "content": msg.get('user', '')})
            messages.append({"role": "assistant", "content": msg.get('assistant', '')})
        
        # Add current query
        messages.append({"role": "user", "content": query})
        
        response = self.client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            temperature=0.7
        )
        
        try:
            import json
            result = json.loads(response.choices[0].message.content)
            
            # Update conversation history
            self.conversation_history.append({
                'user': query,
                'assistant': result['response']
            })
            
            return result
        except:
            return {
                'needs_clarification': False,
                'response': 'Processing your query...',
                'executable_query': query,
                'suggestions': []
            }
    
    def _format_schema(self, schema):
        """Format schema for prompt"""
        return "\n".join([
            f"- {s['column']}: {s['type']} ({s['unique_values']} unique values)"
            for s in schema
        ])