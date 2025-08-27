import json
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy import create_engine, Column, String, DateTime, Text, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings

logger = logging.getLogger(__name__)

Base = declarative_base()

class ChatHistory(Base):
    __tablename__ = "chat_history"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    chat_id = Column(String(255), nullable=False, index=True)
    role = Column(String(50), nullable=False)
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    query_executed = Column(Text, nullable=True)

class SQLContextStorage:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SQLContextStorage, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.engine = None
            self.SessionLocal = None
            self.initialized = True
            self._connect()
    
    def _connect(self):
        try:
            self.engine = create_engine(
                settings.sql_connection_string,
                echo=False,
                pool_pre_ping=True,
                pool_recycle=300
            )
            
            # Create tables if they don't exist
            Base.metadata.create_all(bind=self.engine)
            
            self.SessionLocal = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self.engine
            )
            
            logger.info("SQL Server connection established successfully")
            
        except Exception as e:
            logger.error(f"SQL Server connection failed: {e}. Chat history will not be persisted.")
            self.engine = None
            self.SessionLocal = None
    
    def is_connected(self) -> bool:
        if self.engine is None:
            return False
        try:
            with self.engine.connect() as conn:
                conn.execute("SELECT 1")
            return True
        except:
            return False
    
    def get_session(self) -> Optional[Session]:
        if not self.is_connected():
            return None
        return self.SessionLocal()
    
    def get_chat_history(self, chat_id: str) -> List[Dict[str, Any]]:
        if not self.is_connected():
            return []
        
        session = self.get_session()
        if not session:
            return []
        
        try:
            # Get the most recent messages limited by max_context_messages
            messages = session.query(ChatHistory).filter(
                ChatHistory.chat_id == chat_id
            ).order_by(
                ChatHistory.timestamp.desc()
            ).limit(settings.max_context_messages).all()
            
            # Reverse to get chronological order
            messages = list(reversed(messages))
            
            result = []
            for msg in messages:
                message_dict = {
                    "role": msg.role,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat()
                }
                if msg.query_executed:
                    message_dict["query_executed"] = msg.query_executed
                result.append(message_dict)
            
            return result
            
        except Exception as e:
            logger.error(f"Error retrieving chat history for {chat_id}: {e}")
            return []
        finally:
            session.close()
    
    def save_chat_history(self, chat_id: str, messages: List[Dict[str, Any]], ttl_hours: int = 24):
        if not self.is_connected():
            logger.warning("SQL Server not connected. Chat history not saved.")
            return False
        
        session = self.get_session()
        if not session:
            return False
        
        try:
            # Clear existing history for this chat_id
            session.query(ChatHistory).filter(
                ChatHistory.chat_id == chat_id
            ).delete()
            
            # Add new messages
            for msg in messages:
                timestamp = msg.get("timestamp")
                if timestamp:
                    if isinstance(timestamp, str):
                        timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                else:
                    timestamp = datetime.utcnow()
                
                chat_record = ChatHistory(
                    chat_id=chat_id,
                    role=msg["role"],
                    content=msg["content"],
                    timestamp=timestamp,
                    query_executed=msg.get("query_executed")
                )
                session.add(chat_record)
            
            session.commit()
            
            # Clean up old messages (older than ttl_hours)
            cutoff_time = datetime.utcnow() - timedelta(hours=ttl_hours)
            session.query(ChatHistory).filter(
                ChatHistory.timestamp < cutoff_time
            ).delete()
            
            session.commit()
            logger.debug(f"Chat history saved for {chat_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error saving chat history for {chat_id}: {e}")
            session.rollback()
            return False
        finally:
            session.close()
    
    def add_message_to_history(self, chat_id: str, role: str, content: str, query: Optional[str] = None):
        if not self.is_connected():
            logger.warning("SQL Server not connected. Message not saved.")
            return False
        
        session = self.get_session()
        if not session:
            return False
        
        try:
            chat_record = ChatHistory(
                chat_id=chat_id,
                role=role,
                content=content,
                timestamp=datetime.utcnow(),
                query_executed=query
            )
            session.add(chat_record)
            session.commit()
            
            # Keep only the most recent messages
            messages = session.query(ChatHistory).filter(
                ChatHistory.chat_id == chat_id
            ).order_by(ChatHistory.timestamp.desc()).all()
            
            if len(messages) > settings.max_context_messages:
                # Delete older messages
                messages_to_delete = messages[settings.max_context_messages:]
                for msg in messages_to_delete:
                    session.delete(msg)
                session.commit()
            
            logger.debug(f"Message added to history for {chat_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error adding message to history for {chat_id}: {e}")
            session.rollback()
            return False
        finally:
            session.close()
    
    def clear_chat_history(self, chat_id: str) -> bool:
        if not self.is_connected():
            return False
        
        session = self.get_session()
        if not session:
            return False
        
        try:
            session.query(ChatHistory).filter(
                ChatHistory.chat_id == chat_id
            ).delete()
            session.commit()
            logger.info(f"Chat history cleared for {chat_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error clearing chat history for {chat_id}: {e}")
            session.rollback()
            return False
        finally:
            session.close()
    
    def close(self):
        if self.engine:
            self.engine.dispose()
            logger.info("SQL Server connection closed")

# Create singleton instance
sql_context_storage = SQLContextStorage()