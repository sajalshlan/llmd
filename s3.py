from fastapi import FastAPI, HTTPException, Request, Header, Depends
from fastapi.responses import PlainTextResponse, JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import requests
from readability import Document
from markdownify import markdownify
import re
from typing import Optional
from urllib.parse import unquote
import razorpay
from sqlalchemy.orm import Session
import secrets
import hmac
import hashlib

# from .models import SessionLocal, User
# from .config import get_settings

# Initialize FastAPI and Razorpay
app = FastAPI()
# settings = get_settings()
# razorpay_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

# Initialize rate limiter
# limiter = Limiter(key_func=get_remote_address)
# app.state.limiter = limiter
# app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# # Database dependency
# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()

def clean_text(text):
    text = re.sub(r'\\[ntr]', ' ', text)
    text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
    text = re.sub(r' +', ' ', text)
    return text.strip()

# def get_user_tier(api_key: str, db: Session) -> str:
#     """Determine user tier based on API key"""
#     if not api_key:
#         return "free"
    
#     user = db.query(User).filter(User.api_key == api_key, User.is_active == True).first()
#     return user.tier if user else "free"

# def rate_limit_by_tier(request: Request, api_key: Optional[str], db: Session):
#     """Apply rate limit based on user tier"""
#     tier = get_user_tier(api_key, db)
#     if tier == "premium":
#         return limiter.limit("100/minute")(request)
#     return limiter.limit("5/minute")(request)

# def generate_api_key() -> str:
#     """Generate a secure API key"""
#     return secrets.token_urlsafe(32)

@app.get("/{url:path}")
async def convert_to_markdown(
    request: Request,
    url: str,
    api_key: Optional[str] = Header(None, alias="X-API-Key"),
    # db: Session = Depends(get_db)
):
    # Apply rate limiting based on tier
    # rate_limit_by_tier(request, api_key, db)
    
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

# # Payment and subscription endpoints
# @app.post("/create-order")
# async def create_order(
#     request: Request,
#     email: str,
#     db: Session = Depends(get_db)
# ):
#     try:
#         # Create Razorpay Order
#         order_data = {
#             'amount': settings.SUBSCRIPTION_AMOUNT,  # amount in paise
#             'currency': 'INR',
#             'receipt': f'order_{secrets.token_hex(4)}',
#             'notes': {
#                 'email': email
#             }
#         }
        
#         order = razorpay_client.order.create(data=order_data)
        
#         return JSONResponse({
#             'order_id': order['id'],
#             'amount': order['amount'],
#             'currency': order['currency'],
#             'key': settings.RAZORPAY_KEY_ID
#         })
#     except Exception as e:
#         raise HTTPException(status_code=400, detail=str(e))

# @app.post("/webhook")
# async def webhook_received(
#     request: Request,
#     db: Session = Depends(get_db)
# ):
#     # Verify webhook signature
#     webhook_signature = request.headers.get("x-razorpay-signature", "")
#     webhook_body = await request.body()
    
#     try:
#         # Verify the webhook signature
#         razorpay_client.utility.verify_webhook_signature(
#             webhook_body.decode(),
#             webhook_signature,
#             settings.RAZORPAY_KEY_SECRET
#         )
        
#         # Parse the webhook data
#         webhook_data = await request.json()
        
#         # Handle payment success
#         if webhook_data.get('event') == 'payment.captured':
#             payment = webhook_data['payload']['payment']['entity']
#             order_id = payment['order_id']
            
#             # Get order details to fetch email from notes
#             order = razorpay_client.order.fetch(order_id)
#             email = order['notes']['email']
            
#             # Create new user with premium access
#             api_key = generate_api_key()
#             new_user = User(
#                 email=email,
#                 api_key=api_key,
#                 tier="premium",
#                 stripe_customer_id=payment['id']  # Using payment ID as customer ID
#             )
#             db.add(new_user)
#             db.commit()
            
#             # Here you should also send an email to the user with their API key
            
#         return JSONResponse({"status": "success"})
#     except Exception as e:
#         raise HTTPException(status_code=400, detail=str(e))

# @app.get("/success")
# async def success_url():
#     return {"message": "Payment successful! Check your email for API key."}

# @app.get("/cancel")
# async def cancel_url():
#     return {"message": "Payment cancelled"}

# # Add a simple frontend for payment
# @app.get("/subscribe")
# async def subscribe_page():
#     return """
#     <html>
#         <head><title>Subscribe to Premium</title></head>
#         <body>
#             <h1>Subscribe to Premium</h1>
#             <form id="payment-form">
#                 <input type="email" id="email" placeholder="Enter your email" required>
#                 <button type="submit">Subscribe (₹999/month)</button>
#             </form>
#             <script src="https://checkout.razorpay.com/v1/checkout.js"></script>
#             <script>
#                 document.getElementById('payment-form').onsubmit = async (e) => {
#                     e.preventDefault();
#                     const email = document.getElementById('email').value;
                    
#                     // Create order
#                     const response = await fetch('/create-order', {
#                         method: 'POST',
#                         headers: {'Content-Type': 'application/json'},
#                         body: JSON.stringify({email})
#                     });
#                     const data = await response.json();
                    
#                     // Open Razorpay checkout
#                     const options = {
#                         key: data.key,
#                         amount: data.amount,
#                         currency: data.currency,
#                         order_id: data.order_id,
#                         name: 'URL to Markdown Converter',
#                         description: 'Premium Subscription',
#                         handler: function(response) {
#                             window.location.href = '/success';
#                         },
#                         prefill: {
#                             email: email
#                         }
#                     };
#                     const rzp = new Razorpay(options);
#                     rzp.open();
#                 };
#             </script>
#         </body>
#     </html>
#     """