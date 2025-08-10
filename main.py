

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import os
from datetime import datetime

from models import (
    Conversation, Message, Chat, 
    ChatRequest, ChatResponse, LoginRequest, LoginResponse, 
    ConversationSummary, ConversationDetail
)
from database import get_db, create_tables
from auth import create_access_token, verify_token
from gita_processor import GitaProcessor
from chat_service import ChatService

# Initialize FastAPI
app = FastAPI(title="Bhagavad Gita Chatbot API")
PDF_PATH="data/gita.pdf"
gita_processor = GitaProcessor(PDF_PATH)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# PDF path (absolute)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PDF_PATH = os.path.join(BASE_DIR, "data", "gita.pdf")
chat_service = ChatService()

# Demo users
demo_users = {
    "arjuna@gita.com": {
        "password": "dharma123",
        "name": "Arjuna"
    },
    "krishna@gita.com": {
        "password": "wisdom123", 
        "name": "Krishna"
    },
    "vyasa@gita.com": {
        "password": "knowledge123",
        "name": "Vyasa"
    }
}

# Utility function to generate conversation titles
def generate_conversation_title(first_message: str) -> str:
    """Generate a title based on the first message"""
    # Take first 50 characters and clean up
    title = first_message.strip()[:50]
    if len(first_message) > 50:
        title += "..."
    return title

# Startup event
@app.on_event("startup")
async def startup_event():
    create_tables()

# Auth helper
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    username = verify_token(token)
    if not username:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    return username

# Login
@app.post("/api/login", response_model=LoginResponse)
async def login(login_data: LoginRequest):
    user = demo_users.get(login_data.email)
    if not user or user["password"] != login_data.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    access_token = create_access_token(data={"sub": login_data.email})
    return LoginResponse(
        access_token=access_token,
        user_name=user["name"],
        email=login_data.email
    )

# Get demo users for autofill
@app.get("/api/users")
async def get_demo_users():
    return [
        {"email": email, "name": user["name"], "password": user["password"]} 
        for email, user in demo_users.items()
    ]

# NEW: Chat endpoint with conversation support
@app.post("/api/chat", response_model=ChatResponse)
async def chat(
    chat_request: ChatRequest,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        print(f"Received message: {chat_request.message}")
        print(f"Conversation ID: {chat_request.conversation_id}")
        
        # Get relevant verses
        relevant_verses = gita_processor.find_relevant_verse(chat_request.message)
        verse = relevant_verses[0] if relevant_verses else {}
        
        # Generate response
        response_text = await chat_service.generate_response(chat_request.message, relevant_verses)
        
        # Handle conversation
        if chat_request.conversation_id:
            # Continue existing conversation
            conversation = db.query(Conversation).filter(
                Conversation.id == chat_request.conversation_id,
                Conversation.user_email == current_user
            ).first()
            
            if not conversation:
                raise HTTPException(status_code=404, detail="Conversation not found")
            
            # Update conversation timestamp
            conversation.updated_at = datetime.now()
        else:
            # Create new conversation
            conversation_title = generate_conversation_title(chat_request.message)
            conversation = Conversation(
                user_email=current_user,
                title=conversation_title,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            db.add(conversation)
            db.flush()  # Get the ID before committing
        
        # Add user message
        user_message = Message(
            conversation_id=conversation.id,
            message_type="user",
            content=chat_request.message,
            created_at=datetime.now()
        )
        db.add(user_message)
        
        # Add bot response
        bot_message = Message(
            conversation_id=conversation.id,
            message_type="bot",
            content=response_text,
            verse_reference=verse.get('reference', ''),
            chapter=verse.get('chapter', 0),
            verse_number=verse.get('verse', 0),
            created_at=datetime.now()
        )
        db.add(bot_message)
        
        db.commit()
        print(f"Saved to conversation {conversation.id}")
        
        return ChatResponse(
            response=response_text,
            verse_reference=verse.get('reference', ''),
            sanskrit_verse=verse.get('sanskrit', ''),
            english_translation=verse.get('english', ''),
            chapter=verse.get('chapter', 0),
            verse_number=verse.get('verse', 0),
            conversation_id=conversation.id
        )
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

# NEW: Get conversations list (replaces chat-history)
@app.get("/api/conversations", response_model=List[ConversationSummary])
async def get_conversations(
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    conversations = db.query(Conversation).filter(
        Conversation.user_email == current_user
    ).order_by(Conversation.updated_at.desc()).all()
    
    result = []
    for conv in conversations:
        # Get message count and last message
        messages = db.query(Message).filter(Message.conversation_id == conv.id).all()
        last_user_message = next((m.content for m in reversed(messages) if m.message_type == "user"), "")
        
        result.append(ConversationSummary(
            id=conv.id,
            title=conv.title,
            created_at=conv.created_at,
            updated_at=conv.updated_at,
            message_count=len(messages),
            last_message=last_user_message[:100] + ("..." if len(last_user_message) > 100 else "")
        ))
    
    return result

# NEW: Get specific conversation details
@app.get("/api/conversations/{conversation_id}", response_model=ConversationDetail)
async def get_conversation_detail(
    conversation_id: int,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_email == current_user
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    messages = db.query(Message).filter(
        Message.conversation_id == conversation_id
    ).order_by(Message.created_at.asc()).all()
    
    message_list = []
    for msg in messages:
        message_dict = {
            "id": msg.id,
            "type": msg.message_type,
            "content": msg.content,
            "created_at": msg.created_at.isoformat(),
        }
        if msg.message_type == "bot":
            message_dict.update({
                "verse_reference": msg.verse_reference,
                "chapter": msg.chapter,
                "verse_number": msg.verse_number
            })
        message_list.append(message_dict)
    
    return ConversationDetail(
        id=conversation.id,
        title=conversation.title,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        messages=message_list
    )

# NEW: Delete conversation
@app.delete("/api/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: int,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_email == current_user
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Delete all messages in the conversation
    db.query(Message).filter(Message.conversation_id == conversation_id).delete()
    # Delete the conversation
    db.delete(conversation)
    db.commit()
    
    return {"message": "Conversation deleted successfully"}

# Keep old endpoint for backward compatibility
@app.get("/api/chat-history")
async def get_chat_history_old(
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Redirect to new conversations endpoint
    return await get_conversations(current_user, db)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)