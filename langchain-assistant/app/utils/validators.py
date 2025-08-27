import re
import logging
from typing import List

logger = logging.getLogger(__name__)

class SQLValidator:
    FORBIDDEN_KEYWORDS = [
        'DELETE', 'UPDATE', 'INSERT', 'DROP', 'ALTER', 'TRUNCATE',
        'CREATE', 'REPLACE', 'MERGE', 'BULK', 'EXEC', 'EXECUTE',
        'SP_', 'XP_', 'OPENROWSET', 'OPENQUERY', 'OPENDATASOURCE'
    ]
    
    FORBIDDEN_PATTERNS = [
        r';\s*DELETE',
        r';\s*UPDATE', 
        r';\s*DROP',
        r';\s*INSERT',
        r'--',
        r'/\*',
        r'\*/',
        r'xp_cmdshell',
        r'sp_executesql'
    ]

    @classmethod
    def is_safe_query(cls, query: str) -> tuple[bool, str]:
        if not query or not query.strip():
            return False, "Empty query"
        
        query_upper = query.upper().strip()
        
        for keyword in cls.FORBIDDEN_KEYWORDS:
            if keyword in query_upper:
                return False, f"Forbidden keyword detected: {keyword}"
        
        for pattern in cls.FORBIDDEN_PATTERNS:
            if re.search(pattern, query, re.IGNORECASE):
                return False, f"Forbidden pattern detected: {pattern}"
        
        if not query_upper.startswith('SELECT') and not query_upper.startswith('WITH'):
            return False, "Only SELECT queries are allowed"
        
        semicolon_count = query.count(';')
        if semicolon_count > 1:
            return False, "Multiple statements not allowed"
        
        return True, "Query is safe"

    @classmethod
    def sanitize_query(cls, query: str) -> str:
        query = query.strip()
        if query.endswith(';'):
            query = query[:-1]
        return query

class InputValidator:
    @classmethod
    def validate_chat_id(cls, chat_id: str) -> tuple[bool, str]:
        if not chat_id or not chat_id.strip():
            return False, "Chat ID cannot be empty"
        
        if len(chat_id) > 100:
            return False, "Chat ID too long (max 100 characters)"
        
        if not re.match(r'^[a-zA-Z0-9_-]+$', chat_id):
            return False, "Chat ID contains invalid characters"
        
        return True, "Valid chat ID"

    @classmethod
    def validate_message(cls, message: str) -> tuple[bool, str]:
        if not message or not message.strip():
            return False, "Message cannot be empty"
        
        if len(message) > 5000:
            return False, "Message too long (max 5000 characters)"
        
        suspicious_patterns = [
            r'<script',
            r'javascript:',
            r'eval\(',
            r'document\.',
            r'window\.'
        ]
        
        for pattern in suspicious_patterns:
            if re.search(pattern, message, re.IGNORECASE):
                return False, f"Suspicious content detected: {pattern}"
        
        return True, "Valid message"

    @classmethod
    def sanitize_input(cls, text: str) -> str:
        text = text.strip()
        
        text = re.sub(r'[<>]', '', text)
        
        return text[:5000]