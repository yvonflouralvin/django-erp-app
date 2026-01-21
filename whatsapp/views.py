from django.shortcuts import render
from django.http import HttpResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import *
from core.models import User


# Create your views here.

"""

{
  "object": "whatsapp_business_account",
  "entry": [{
      "id": "WHATSAPP_BUSINESS_ACCOUNT_ID",
      "changes": [{
          "value": {
              "messaging_product": "whatsapp",
              "metadata": {
                  "display_phone_number": "PHONE_NUMBER",
                  "phone_number_id": "PHONE_NUMBER_ID"
              },
              # specific Webhooks payload            
          },
          "field": "messages"
        }]
    }]
}

{
    "entry": [
            {
                "id": "301192016410174", 
                "changes": [
                    {
                        "field": "messages", 
                        "value": {
                            "contacts": [
                                    {
                                        "wa_id": "243997300492", 
                                        "profile": {"name": "Yvon Flour Alvin"}
                                    }
                            ], 
                            "messages": [
                                {
                                    "id": "wamid.HBgMMjQzOTk3MzAwNDkyFQIAEhgUM0FENEJFMjFGMjdDQzgwOTI2MzkA", 
                                    "from": "243997300492", 
                                    "text": {
                                        "body": "Ok"
                                    }, 
                                    "type": "text", 
                                    "timestamp": "1741964544"
                                }
                            ], 
                            "metadata": {
                                "phone_number_id": "278676018667482", 
                                "display_phone_number": "15556096011"
                            }, 
                            "messaging_product": "whatsapp"
                        }
                    }
                ]
            }
        ], 
    "object": "whatsapp_business_account"
} 

"""


@api_view(['GET', 'POST', 'DELETE', 'PUT'])
@permission_classes([AllowAny])
def webhooks_subscribe(request):
    mode = request.GET.get('hub.mode', 'none')
    challenge = request.GET.get('hub.challenge', 'none')
    verify_token = request.GET.get('hub.verify_token', 'none')

    if request.method == "POST" : 
        print(request.data)
        wt_msg = WhatsappMessage()
        wt_msg.content = request.data
        wt_msg.save() 

        # Nous verifions si c'est un message 
        if request.data.get('entry') and request.data['entry'][0].get('changes'):
            changes = request.data['entry'][0]['changes'][0]
            if changes.get('value') and changes['value'].get('messages'):
                message = changes['value']['messages'][0]
                if message.get('type') == 'text':
                    phone = message.get('from')
                    text = message['text'].get('body')
                    wt_msg.phone = phone
                    wt_msg.type = 'incoming'
                    wt_msg.save()

                    # Look for user with matching phone number
                    # Try exact match first
                    user = User.objects.filter(phone=phone).first()
                    if not user:
                        # Try without country code
                        phone_without_prefix = phone[3:] if phone.startswith('243') else phone
                        user = User.objects.filter(phone=phone_without_prefix).first()
                    
                    if user:
                        # Found matching user, can add additional logic here
                        pass

    return HttpResponse(challenge)


