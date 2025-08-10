# # from pydantic import BaseModel
# # from typing import List, Optional
# # from datetime import datetime
# # from sqlalchemy import Column, Integer, String, DateTime, Text, create_engine
# # from sqlalchemy.ext.declarative import declarative_base
# # from sqlalchemy.orm import sessionmaker
# # from datetime import datetime

# # Base = declarative_base()

# # # SQLAlchemy Models
# # class Chat(Base):
# #     __tablename__ = "chats"
    
# #     id = Column(Integer, primary_key=True, index=True)
# #     user_email = Column(String, index=True)
# #     message = Column(Text)
# #     response = Column(Text)
# #     verse_reference = Column(String)
# #     chapter = Column(Integer)
# #     verse_number = Column(Integer)
# #     created_at = Column(DateTime, default=datetime.utcnow)

# # # Pydantic Models
# # class LoginRequest(BaseModel):
# #     email: str
# #     password: str

# # class LoginResponse(BaseModel):
# #     access_token: str
# #     user_name: str
# #     email: str

# # class ChatRequest(BaseModel):
# #     message: str

# # class ChatResponse(BaseModel):
# #     response: str
# #     verse_reference: str
# #     sanskrit_verse: str
# #     english_translation: str
# #     chapter: int
# #     verse_number: int

# # class ChatHistoryResponse(BaseModel):
# #     id: int
# #     message: str
# #     response: str
# #     verse_reference: str
# #     created_at: datetime


# from pydantic import BaseModel
# from typing import List, Optional
# from datetime import datetime
# from sqlalchemy import Column, Integer, String, DateTime, Text, create_engine
# from sqlalchemy.ext.declarative import declarative_base
# from sqlalchemy.orm import sessionmaker

# Base = declarative_base()

# # SQLAlchemy Models
# class Chat(Base):
#     __tablename__ = "chats"
    
#     id = Column(Integer, primary_key=True, index=True)
#     user_email = Column(String, index=True)
#     message = Column(Text)
#     response = Column(Text)
#     verse_reference = Column(String)
#     chapter = Column(Integer)
#     verse_number = Column(Integer)
#     created_at = Column(DateTime, default=datetime.now)  # Changed from datetime.utcnow

# # Pydantic Models
# class LoginRequest(BaseModel):
#     email: str
#     password: str

# class LoginResponse(BaseModel):
#     access_token: str
#     user_name: str
#     email: str

# class ChatRequest(BaseModel):
#     message: str

# class ChatResponse(BaseModel):
#     response: str
#     verse_reference: str
#     sanskrit_verse: str
#     english_translation: str
#     chapter: int
#     verse_number: int

# class ChatHistoryResponse(BaseModel):
#     id: int
#     message: str
#     response: str
#     verse_reference: str
#     created_at: datetime

# # New model for detailed chat view
# class DetailedChatResponse(BaseModel):
#     id: int
#     message: str
#     response: str
#     verse_reference: str
#     chapter: int
#     verse_number: int
#     created_at: datetime


from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, create_engine, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship

Base = declarative_base()

# SQLAlchemy Models
class Conversation(Base):
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_email = Column(String, index=True)
    title = Column(String)  # Auto-generated title based on first message
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # Relationship to messages
    messages = relationship("Message", back_populates="conversation")

class Message(Base):
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    message_type = Column(String)  # 'user' or 'bot'
    content = Column(Text)
    verse_reference = Column(String, nullable=True)
    chapter = Column(Integer, nullable=True)
    verse_number = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    
    # Relationship to conversation
    conversation = relationship("Conversation", back_populates="messages")

# Keep the old Chat model for backward compatibility (optional)
class Chat(Base):
    __tablename__ = "chats"
    
    id = Column(Integer, primary_key=True, index=True)
    user_email = Column(String, index=True)
    message = Column(Text)
    response = Column(Text)
    verse_reference = Column(String)
    chapter = Column(Integer)
    verse_number = Column(Integer)
    created_at = Column(DateTime, default=datetime.now)

# Pydantic Models
class LoginRequest(BaseModel):
    email: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    user_name: str
    email: str

class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[int] = None  # If None, create new conversation

class ChatResponse(BaseModel):
    response: str
    verse_reference: str
    sanskrit_verse: str
    english_translation: str
    chapter: int
    verse_number: int
    conversation_id: int

class ConversationSummary(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int
    last_message: str

class ConversationDetail(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime
    messages: List[dict]  # List of messages in the conversation

class ChatHistoryResponse(BaseModel):
    id: int
    message: str
    response: str
    verse_reference: str
    created_at: datetime