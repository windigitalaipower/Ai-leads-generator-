import google.generativeai as genai
from googleapiclient.discovery import build

def get_leads(query, api_key, cse_id):
    service = build("customsearch", "v1", developerKey=api_key)
    res = service.cse().list(q=query, cx=cse_id).execute()
    return [item['link'] for item in res.get('items', [])]

def analyze_lead(url, gemini_key):
    genai.configure(api_key=gemini_key)
    model = genai.GenerativeModel('gemini-pro')
    prompt = f"Analyze {url} and extract Company Name, Email, and Phone. Format as JSON."
    response = model.generate_content(prompt)
    return response.text
