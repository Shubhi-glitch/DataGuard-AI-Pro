from openai import OpenAI, OpenAIError
import os
from dotenv import load_dotenv
import json

load_dotenv()

class AIUnavailable(Exception):
    """The AI service is not configured or did not answer."""


class AIEngine:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise AIUnavailable("Set GROQ_API_KEY to turn on AI suggestions and questions.")
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1",
            timeout=30,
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
        
        return self._complete(prompt, max_tokens=1500)
    
    def answer_question(self, question: str, analysis: dict) -> str:
        prompt = f"""
        You are a data analyst. Answer this question based on the dataset analysis:
        
        Question: {question}
        
        Dataset Analysis: {json.dumps(analysis, indent=2)}
        
        Give a clear, concise answer.
        """
        
        return self._complete(prompt, max_tokens=500)

    def _complete(self, prompt: str, max_tokens: int) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
            )
        except OpenAIError as exc:
            raise AIUnavailable(f"The AI service did not answer ({type(exc).__name__}).") from exc
        return response.choices[0].message.content
