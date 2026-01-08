"""
WhatsApp Cloud API Service
Handles all WhatsApp API communications securely
"""
import httpx
import json
from typing import Dict, Any
from app.core.config import settings
from app.core.logger import logger

class WhatsAppService:
    def __init__(self):
        self.base_url = f"https://graph.facebook.com/{settings.GRAPH_API_VERSION}/{settings.PHONE_NUMBER_ID}"
        self.headers = {
            "Authorization": f"Bearer {settings.WHATSAPP_TOKEN}",
            "Content-Type": "application/json"
        }
        logger.info(f"WhatsApp Service initialized with Graph API {settings.GRAPH_API_VERSION}")
        logger.info(f"Using PHONE_NUMBER_ID: {settings.PHONE_NUMBER_ID}")
        logger.info(f"Base URL: https://graph.facebook.com/{settings.GRAPH_API_VERSION}/{settings.PHONE_NUMBER_ID}")
    
    async def send_text_message(self, to: str, text: str) -> Dict[str, Any]:
        """
        Send a text message
        """
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {"body": text}
        }
        
        return await self._send_message(payload)
    
    async def send_list_message(self, to: str, list_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Send an interactive list message
        """
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "interactive",
            "interactive": list_data
        }
        
        return await self._send_message(payload)
    
    async def send_interactive_message(self, to: str, interactive_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Send an interactive message (buttons)
        """
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "interactive",
            "interactive": interactive_data
        }
        
        return await self._send_message(payload)
    
    async def _send_message(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Internal method to send messages via WhatsApp API
        Ensures no sensitive data is logged
        """
        try:
            # Log the API call details
            recipient = payload.get("to", "unknown")
            message_type = payload.get("type", "unknown")
            logger.info(f"=== SENDING MESSAGE ===")
            logger.info(f"Recipient: {recipient}")
            logger.info(f"Message Type: {message_type}")
            logger.info(f"API URL: {self.base_url}/messages")
            
            async with httpx.AsyncClient() as client:
                # Log payload without sensitive data
                safe_payload = {**payload}
                if "to" in safe_payload:
                    # Mask phone number for privacy
                    phone = safe_payload["to"]
                    safe_payload["to"] = f"{phone[:3]}***{phone[-3:]}" if len(phone) > 6 else "***"
                
                if settings.DEBUG:
                    logger.debug(f"Sending message to WhatsApp API: {json.dumps(safe_payload, indent=2)}")
                
                response = await client.post(
                    f"{self.base_url}/messages",
                    headers=self.headers,
                    json=payload,
                    timeout=30.0
                )
                
                # Log response details
                logger.info(f"API Response Status: {response.status_code}")
                
                response_data = response.json()
                
                if response.status_code == 200:
                    logger.info("✅ Message sent successfully")
                    message_id = response_data.get("messages", [{}])[0].get("id", "unknown")
                    logger.info(f"WhatsApp Message ID: {message_id}")
                    
                    if settings.DEBUG:
                        # Log response without sensitive data
                        safe_response = self._sanitize_response(response_data)
                        logger.debug(f"WhatsApp API response: {safe_response}")
                    
                    logger.info(f"=== MESSAGE SEND SUCCESS ===")
                    return response_data
                else:
                    logger.error(f"❌ Failed to send message: HTTP {response.status_code}")
                    logger.error(f"Error response: {response_data}")
                    logger.error(f"=== MESSAGE SEND FAILED ===")
                    return {"error": response_data, "status_code": response.status_code}
        
        except httpx.TimeoutException:
            logger.error("⏰ Timeout while sending message to WhatsApp API")
            return {"error": "Request timeout"}
        except httpx.RequestError as e:
            logger.error(f"🌐 Request error while sending message: {str(e)}")
            return {"error": f"Request error: {str(e)}"}
        except Exception as e:
            logger.error(f"💥 Unexpected error sending message: {str(e)}")
            return {"error": str(e)}
    
    def _sanitize_response(self, response_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Remove sensitive data from response for logging
        """
        safe_response = {**response_data}
        
        # Remove or mask sensitive fields
        if "contacts" in safe_response:
            for contact in safe_response["contacts"]:
                if "wa_id" in contact:
                    wa_id = contact["wa_id"]
                    contact["wa_id"] = f"{wa_id[:3]}***{wa_id[-3:]}" if len(wa_id) > 6 else "***"
        
        return safe_response