from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import PlainTextResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import requests
from readability import Document
from markdownify import markdownify
import re
from urllib.parse import unquote

# Initialize FastAPI with limiter
app = FastAPI()
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

def clean_text(text):
    text = re.sub(r'\\[ntr]', ' ', text)
    text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
    text = re.sub(r' +', ' ', text)
    return text.strip()

@app.get("/{url:path}")
@limiter.limit("10/minute")  # Limit to 10 requests per minute per IP
async def convert_to_markdown(request: Request, url: str):  # Added request parameter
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