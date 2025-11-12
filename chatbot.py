from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from typing import List, Dict
import uvicorn
import logging
import os
from nlp_processor import NLPProcessor
from pdf_generator import PDFGenerator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="Supermarket Assistant Chatbot")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
nlp_processor = NLPProcessor()
pdf_generator = PDFGenerator()

# Store user sessions (in production, use a proper session management)
user_sessions: Dict[str, List] = {}

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"

class ChatResponse(BaseModel):
    response: str
    items_found: List[Dict[str, str]] = []
    pdf_generated: bool = False
    pdf_filename: str = ""

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Main chat endpoint for processing user messages."""
    try:
        user_message = request.message.strip()
        session_id = request.session_id
        
        logger.info(f"Processing message: {user_message} for session: {session_id}")
        
        # Initialize session if not exists
        if session_id not in user_sessions:
            user_sessions[session_id] = []
        
        # Check for end conversation keywords
        end_keywords = ["done", "finish", "complete", "generate list", "print", "that's all", "no more"]
        is_ending = any(keyword in user_message.lower() for keyword in end_keywords)
        
        if is_ending and user_sessions[session_id]:
            # Generate PDF with all items from the session
            items_for_pdf = [(item['name'], item['shelf']) for item in user_sessions[session_id]]
            pdf_filename = pdf_generator.generate_shopping_list(items_for_pdf)
            
            # Create response
            response_text = f"Here's your complete shopping list with {len(items_for_pdf)} items. "
            response_text += f"PDF has been generated: {os.path.basename(pdf_filename)}"
            
            # Clear session
            user_sessions[session_id] = []
            
            return ChatResponse(
                response=response_text,
                items_found=[{"name": item[0], "shelf": item[1]} for item in items_for_pdf],
                pdf_generated=True,
                pdf_filename=os.path.basename(pdf_filename)
            )
        
        # Process the message with NLP
        found_items = nlp_processor.process_shopping_request(user_message)
        
        if not found_items:
            return ChatResponse(
                response="I couldn't find any items in your message that stored in our supermarket. Please tell me what you'd like to buy. For example: 'I need apples, milk, and bread'.",
                items_found=[]
            )
        
        # Add found items to session (preventing duplicates)
        response_items = []
        existing_names = {item["name"].lower().rstrip('s') for item in user_sessions[session_id]}
        skipped_items = []
        
        for item_name, shelf in found_items:
            normalized_name = item_name.lower().rstrip('s')
            if normalized_name not in existing_names:
                item_dict = {"name": item_name.title(), "shelf": shelf}
                user_sessions[session_id].append(item_dict)
                response_items.append(item_dict)
                existing_names.add(normalized_name)
            else:
                skipped_items.append(item_name.title())
        
        # Create response message
        if len(response_items) == 1:
            item_name = response_items[0]["name"]
            shelf = response_items[0]["shelf"]
            response_text = f"Great! I found {item_name} at {shelf}. "
        elif len(response_items) > 1:
            item_list = [f"{item['name']} at {item['shelf']}" for item in response_items]
            response_text = f"Great! I found these new items: {', '.join(item_list)}. "
        else:
            response_text = ""
        
        # Handle skipped items
        if skipped_items:
            if response_text:
                response_text += f"I found {', '.join(skipped_items)} but they're already in your shopping list. "
            else:
                response_text = f"I found those items but they're already included in your shopping list. "
        
        response_text += f"You now have {len(user_sessions[session_id])} items in your list. "
        response_text += "Tell me more items you need, or say 'done' to generate your shopping list!"
        
        return ChatResponse(
            response=response_text,
            items_found=response_items
        )
        
    except Exception as e:
        logger.error(f"Error processing chat request: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/session/{session_id}")
async def get_session_items(session_id: str):
    """Get all items in a user's session."""
    return {"items": user_sessions.get(session_id, [])}

@app.delete("/session/{session_id}")
async def clear_session(session_id: str):
    """Clear a user's session."""
    if session_id in user_sessions:
        del user_sessions[session_id]
    return {"message": "Session cleared"}

@app.get("/download/{filename}")
async def download_pdf(filename: str):
    """Download generated PDF file."""
    file_path = os.path.join(os.getcwd(), filename)
    if os.path.exists(file_path):
        return FileResponse(
            file_path,
            media_type='application/pdf',
            filename=filename
        )
    raise HTTPException(status_code=404, detail="File not found")

# Mount static files for the web interface
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    """Serve the web interface."""
    html_file = "templates/index.html"
    if os.path.exists(html_file):
        with open(html_file, 'r') as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Supermarket Assistant</title>
    </head>
    <body>
        <h1>Supermarket Assistant Chatbot</h1>
        <p>The chatbot is running! Use the /chat endpoint to interact with it.</p>
        <p>Example: POST to /chat with {"message": "I need apples and milk", "session_id": "user1"}</p>
    </body>
    </html>
    """)

if __name__ == "__main__":
    print("Starting Supermarket Assistant Chatbot...")
    print("Access the API at: http://localhost:8001")
    print("API documentation at: http://localhost:8001/docs")
    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")