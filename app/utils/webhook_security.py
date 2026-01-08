"""
Webhook security utilities for WhatsApp Cloud API
"""
import hmac
import hashlib
from typing import Optional
from fastapi import Request, HTTPException
from app.core.config import settings
from app.core.logger import logger

async def verify_webhook_signature(request: Request, body: bytes) -> bool:
    """
    Verify webhook signature using Meta App Secret
    
    Args:
        request: FastAPI request object
        body: Raw request body bytes
        
    Returns:
        bool: True if signature is valid or verification is disabled
        
    Raises:
        HTTPException: If signature verification fails
    """
    if not settings.WEBHOOK_SECRET:
        logger.warning("Webhook signature verification disabled - WEBHOOK_SECRET not configured")
        return True
    
    # Get signature from headers
    signature_header = request.headers.get("X-Hub-Signature-256")
    if not signature_header:
        logger.error("Missing X-Hub-Signature-256 header")
        raise HTTPException(status_code=403, detail="Missing signature header")
    
    # Extract signature (remove 'sha256=' prefix)
    if not signature_header.startswith("sha256="):
        logger.error("Invalid signature format")
        raise HTTPException(status_code=403, detail="Invalid signature format")
    
    received_signature = signature_header[7:]  # Remove 'sha256=' prefix
    
    # Calculate expected signature
    expected_signature = hmac.new(
        settings.WEBHOOK_SECRET.encode('utf-8'),
        body,
        hashlib.sha256
    ).hexdigest()
    
    # Compare signatures using constant-time comparison
    if not hmac.compare_digest(received_signature, expected_signature):
        logger.error("Webhook signature verification failed")
        raise HTTPException(status_code=403, detail="Invalid signature")
    
    logger.debug("Webhook signature verified successfully")
    return True

class MessageDeduplicator:
    """
    Simple in-memory message deduplication
    In production, use Redis or database for persistence
    """
    
    def __init__(self, max_size: int = 10000):
        self.processed_messages = set()
        self.max_size = max_size
    
    def is_duplicate(self, message_id: str) -> bool:
        """
        Check if message has already been processed
        """
        if message_id in self.processed_messages:
            return True
        
        # Add to processed set
        self.processed_messages.add(message_id)
        
        # Simple cleanup to prevent memory bloat
        if len(self.processed_messages) > self.max_size:
            # Remove oldest half of messages (simple approach)
            old_messages = list(self.processed_messages)[:self.max_size // 2]
            for msg_id in old_messages:
                self.processed_messages.discard(msg_id)
        
        return False

# Global deduplicator instance
message_deduplicator = MessageDeduplicator()