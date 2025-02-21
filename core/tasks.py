# myapp/consumers.py

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from slugify import slugify


class UserConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # Le nom du canal (salle de chat) est passé via l'URL
        self.room_name = "user"
        self.room_group_name = f"user_{self.room_name}"
        # Joindre un groupe de diffusion
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()
        
        user = self.scope['user']
        if user is not None :

            self.user = self.scope["user"]
            self.group_name = f"user_{slugify(self.user['username'])}"  # Crée un groupe unique basé sur le nom d'utilisateur

            # Ajouter l'utilisateur à son groupe
            await self.channel_layer.group_add(
                self.group_name,
                self.channel_name
            )

            # Ajouter l'utilisateur à son groupe
            await self.channel_layer.group_add(
                self.group_name,
                self.channel_name
            )

            await self.send(text_data=json.dumps({
                    'message': f'Tu es bien connecté!',
                    'user': user
            })) 
        else :
            # Refuser la connexion si non authentifié
            await self.close()

    async def disconnect(self, close_code):
        # Quitter le groupe de diffusion
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    # Recevoir un message WebSocket de l'utilisateur
    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message = text_data_json['message']

        # # Envoyer un message à tout le groupe
        # await self.channel_layer.group_send(
        #     self.room_group_name,
        #     {
        #         'type': 'task_message',
        #         'message': message
        #     }
        # )

    # Recevoir un message du groupe de diffusion
    async def user_message(self, event):
        message = event['message']

        # Envoyer le message au WebSocket
        await self.send(text_data=json.dumps({
            'message': message
        }))


def send_job_answer(username: str, uuid: str, payload: dict ):
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f'user_{slugify(username)}',
        {
            'type': 'user.message',  # Custom message type defined in your consumer
            'message': {
                "jobId": uuid,
                "payload": payload
            },
        }
    )