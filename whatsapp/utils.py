import requests
import json
import os
from datetime import datetime
from functools import wraps

def send_whatsapp_message(to_number, message, attachment_url=None):
    """
    Send a WhatsApp message using the WhatsApp Business API
    
    Args:
        to_number (str): Recipient's phone number
        message (str): Message text to send
        attachment_url (str, optional): URL of media attachment
        
    Returns:
        dict: Response containing success status and details
    """
    # Get WhatsApp API credentials from environment variables
    WHATSAPP_API_TOKEN = os.environ.get('WHATSAPP_API_TOKEN')
    WHATSAPP_API_URL = "https://graph.facebook.com/v17.0/FROM_PHONE_ID/messages"
    
    # Validate inputs
    if not to_number or not message:
        return {
            "success": False,
            "error": "Missing required parameters: to_number and message are required"
        }

    # Format the phone number
    to_number = to_number.replace('+', '').replace('-', '').replace(' ', '')
    
    # Base payload
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual", 
        "to": to_number
    }

    # Add message content based on type
    if attachment_url:
        # Determine media type from URL
        media_type = 'image' if any(ext in attachment_url.lower() for ext in ['.jpg','.jpeg','.png','.gif']) else 'document'
        payload.update({
            "type": media_type,
            media_type: {
                "link": attachment_url,
                "caption": message
            }
        })
    else:
        payload.update({
            "type": "text",
            "text": {
                "body": message
            }
        })

    headers = {
        "Authorization": f"Bearer {WHATSAPP_API_TOKEN}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(
            WHATSAPP_API_URL,
            headers=headers,
            data=json.dumps(payload)
        )
        
        response_data = response.json()
        
        if response.status_code == 200:
            return {
                "success": True,
                "message_id": response_data.get('messages', [{}])[0].get('id'),
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "success": False,
                "error": response_data.get('error', {}).get('message', 'Unknown error occurred'),
                "status_code": response.status_code
            }
            
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

# Original function that handles job arguments
def send_message(args):
    """
    Handler for job system that calls the main WhatsApp sending function
    """
    return send_whatsapp_message(
        to_number=args.get('to_number'),
        message=args.get('message'),
        attachment_url=args.get('attachment_url')
    )


