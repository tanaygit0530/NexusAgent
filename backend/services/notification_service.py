import os
import requests
from twilio.rest import Client
from dotenv import load_dotenv

load_dotenv()

class NotificationService:
    def __init__(self):
        self.account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        self.auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.whatsapp_number = os.getenv("TWILIO_WHATSAPP_NUMBER", "whatsapp:+14155238886")
        
        if self.account_sid and self.auth_token:
            self.client = Client(self.account_sid, self.auth_token)
        else:
            self.client = None

    def send_whatsapp(self, to_number: str, message: str):
        if not self.client:
            print(f"Twilio not configured. Would send WhatsApp to {to_number}: {message}")
            return
            
        try:
            message = self.client.messages.create(
                from_=self.whatsapp_number,
                body=message,
                to=to_number
            )
            return message.sid
        except Exception as e:
            print(f"Error sending WhatsApp: {e}")
            return None

    def send_email(self, to_email: str, subject: str, message: str):
        # Generic email sending logic (e.g., using requests to SendGrid)
        print(f"Simulating Email to {to_email}: [{subject}] {message}")
        return True

notification_service = NotificationService()
