from fastapi import FastAPI, HTTPException, Request, Header
from fastapi.responses import PlainTextResponse
from typing import Optional
import requests
from readability import Document
from markdownify import markdownify
import re
from urllib.parse import unquote

app = FastAPI()

def clean_text(text):
    text = re.sub(r'\\[ntr]', ' ', text)
    text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
    text = re.sub(r' +', ' ', text)
    return text.strip()

@app.get("/{url:path}")
async def convert_to_markdown(
    url: str,
):
    try:
        # Decode the URL if it's URL-encoded
        url = unquote(url)
        
        # Add scheme if not present
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
            
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=10)
        
        doc = Document(response.text)
        cleaned_html = doc.content()
        markdown_content = markdownify(cleaned_html, heading_style="ATX")
        cleaned_markdown = clean_text(markdown_content)
        
        return PlainTextResponse(cleaned_markdown)
        
    except requests.RequestException as e:
        raise HTTPException(status_code=400, detail=str(e)) 