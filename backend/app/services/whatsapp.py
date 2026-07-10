"""
Ojas HealthTech - WhatsApp Integration
360dialog API integration with graceful simulation fallback.
"""

import os
import logging
import httpx
from app.core.config import settings

logger = logging.getLogger(__name__)

# Simulation mode for development/testing
_simulation_mode = not settings.WHATSAPP_ENABLED


async def send_whatsapp_message(to_number: str, message: str) -> dict:
    """
    Send a WhatsApp message via 360dialog API.
    Falls back to simulation if API key is not configured.
    
    Args:
        to_number: Recipient phone number (with country code)
        message: Message text
    
    Returns:
        API response or simulation result
    """
    if _simulation_mode:
        logger.info(f"[SIMULATION] WhatsApp to {to_number}: {message[:80]}...")
        return {
            "status": "simulated",
            "message": "WhatsApp simulation mode - no actual message sent",
            "to": to_number,
        }
    
    # Format phone number
    phone = to_number.strip().replace(" ", "").replace("-", "")
    if not phone.startswith("+") and not phone.startswith("91"):
        phone = "91" + phone  # Default India country code
    
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": phone,
        "type": "text",
        "text": {"body": message},
    }
    
    headers = {
        "D360-API-KEY": settings.WHATSAPP_API_KEY,
        "Content-Type": "application/json",
    }
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                settings.WHATSAPP_API_URL,
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
    except httpx.HTTPStatusError as e:
        logger.error(f"WhatsApp API HTTP error: {e.response.status_code} - {e.response.text}")
        raise Exception(f"WhatsApp API error: {e.response.status_code}")
    except httpx.RequestError as e:
        logger.error(f"WhatsApp request error: {e}")
        raise Exception(f"WhatsApp request failed: {str(e)}")


async def send_whatsapp_template(to_number: str, template_name: str, language: str = "en", parameters: list = None) -> dict:
    """
    Send a WhatsApp template message.
    
    Args:
        to_number: Recipient phone number
        template_name: Name of approved template
        language: Language code
        parameters: Template parameters
    """
    if _simulation_mode:
        return {"status": "simulated", "template": template_name}
    
    phone = to_number.strip().replace(" ", "").replace("-", "")
    if not phone.startswith("+") and not phone.startswith("91"):
        phone = "91" + phone
    
    payload = {
        "messaging_product": "whatsapp",
        "to": phone,
        "type": "template",
        "template": {
            "name": template_name,
            "language": {"code": language},
            "components": [],
        },
    }
    
    if parameters:
        payload["template"]["components"] = [{
            "type": "body",
            "parameters": [{"type": "text", "text": str(p)} for p in parameters],
        }]
    
    headers = {
        "D360-API-KEY": settings.WHATSAPP_API_KEY,
        "Content-Type": "application/json",
    }
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                settings.WHATSAPP_API_URL,
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
            return response.json()
    except Exception as e:
        logger.error(f"WhatsApp template error: {e}")
        raise


def is_whatsapp_enabled() -> bool:
    """Check if WhatsApp integration is active."""
    return settings.WHATSAPP_ENABLED
