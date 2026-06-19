from openai import OpenAI
import os
from dotenv import load_dotenv
import json

load_dotenv()

class AIEngine:
    def __init__(self):
        self.client = OpenAI(
            api_key=os.getenv("GROQ_API_KEY"),
            base_url="https://api.groq.com/openai/v1"
        )
        self.model = "llama-3.3-70b-versatile"
    
    def get_suggestions(self, analysis: dict) -> str:
        prompt = f"""
        You are a data quality expert. Analyze this dataset report and give 
        specific, actionable suggestions to fix each issue found.
        
        Dataset Analysis:
        - Rows: {analysis['basic_info']['rows']}
        - Columns: {analysis['basic_info']['columns']}
        - Quality Score: {analysis['quality_score']}/100
        - Missing Values: {json.dumps(analysis['missing_values'], indent=2)}
        - Duplicates: {analysis['duplicates']['count']} rows
        - Inconsistencies: {json.dumps(analysis['inconsistencies'], indent=2)}
        - Anomalies: {json.dumps(analysis['anomalies'], indent=2)}
        
        Give:
        1. Top 3 critical issues to fix
        2. Python code snippets to fix each issue
        3. Overall dataset quality assessment
        4. Best practices recommendation
        
        Be specific and technical.
        """
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1500
        )
        
        return response.choices[0].message.content
    
    def answer_question(self, question: str, analysis: dict) -> str:
        prompt = f"""
        You are a data analyst. Answer this question based on the dataset analysis:
        
        Question: {question}
        
        Dataset Analysis: {json.dumps(analysis, indent=2)}
        
        Give a clear, concise answer.
        """
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500
        )
        
        return response.choices[0].message.content