import streamlit as st
import os
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from googleapiclient.discovery import build
import google.generativeai as genai
import json

# --- CONFIGURATION & SECRETS ---
# API keys ko ab hum Vercel/Render ke 'Environment Variables' se lenge
GEMINI_KEY = os.environ.get("GEMINI_KEY")
SEARCH_KEY = os.environ.get("SEARCH_KEY")
CSE_ID = os.environ.get("CSE_ID")

# Google Sheets Setup
def get_sheet():
    # JSON credentials ko environment variable se load karein
    creds_dict = json.loads(os.environ.get("CREDENTIALS_JSON"))
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
    client = gspread.authorize(creds)
    return client.open("Table Raw").sheet1

# --- CORE FUNCTIONS ---
def search_leads(query):
    service = build("customsearch", "v1", developerKey=SEARCH_KEY)
    res = service.cse().list(q=query, cx=CSE_ID).execute()
    return [item['link'] for item in res.get('items', [])]

def extract_data(url):
    genai.configure(api_key=GEMINI_KEY)
    model = genai.GenerativeModel('gemini-pro')
    prompt = f"Visit {url}, extract Company Name, Email, Phone. Return ONLY JSON format."
    response = model.generate_content(prompt)
    return response.text

# --- UI INTERFACE ---
st.title("🚀 AI Autonomous Lead Generator")
query = st.text_input("Industry to research (e.g., Solar companies in Mumbai)")

if st.button("Generate Leads"):
    sheet = get_sheet()
    links = search_leads(query)
    
    for link in links[:3]: # Testing ke liye top 3
        st.write(f"Researching: {link}")
        data = extract_data(link)
        
        # JSON parse karein aur sheet mein append karein
        try:
            parsed = json.loads(data.replace("```json", "").replace("```", ""))
            sheet.append_row([parsed.get('Company Name'), parsed.get('Email'), parsed.get('Phone'), link])
            st.success("Saved to Sheet!")
        except:
            st.error("Could not parse data.")
  
