import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

client = OpenAI(
    base_url="https://api.groq.com/openai/v1", 
    api_key=api_key
)

def analyze_with_groq(context, doc_type):
    prompt = f"Analyze this {doc_type} data for financial risks: {context}"
    
    # Groq deprecated mixtral-8x7b-32768, gemma-7b-it, and llama-3.1-8b-instant.
    # Current recommended lineup (per console.groq.com/docs/deprecations):
    models_to_try = [
        "openai/gpt-oss-120b",
        "openai/gpt-oss-20b",
        "qwen/qwen3.6-27b"
    ]
    
    for model_name in models_to_try:
        try:
            print(f"--- DEBUG: Trying Groq with model {model_name} ---")
            response = client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                timeout=15.0 # Stop it from hanging forever
            )
            print(f"--- SUCCESS: Report generated using {model_name} ---")
            return response.choices[0].message.content
        except Exception as e:
            print(f"!!! Model {model_name} failed: {str(e)}")
            continue 
            
    return "Error: The Groq API is currently not accepting our model requests. Please check if your API Key is active at console.groq.com"
