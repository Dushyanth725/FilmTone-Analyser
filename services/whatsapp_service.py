import os
import random
import logging
import requests
from datetime import datetime, timedelta

class WhatsAppService:
    def __init__(self):
        self.phone_number_id = os.environ.get('WHATSAPP_PHONE_NUMBER_ID')
        self.access_token = os.environ.get('WHATSAPP_ACCESS_TOKEN')
        self.api_url = f"https://graph.facebook.com/v18.0/{self.phone_number_id}/messages"
        
        if not all([self.phone_number_id, self.access_token]):
            logging.warning("WhatsApp credentials not fully configured")
            self.is_configured = False
        else:
            self.is_configured = True
            logging.info("WhatsApp Service initialized successfully")

    def generate_otp(self):
        """Generate a 6-digit OTP code"""
        return f"{random.randint(100000, 999999)}"

    def send_otp(self, phone_number, otp_code):
        """Send OTP via WhatsApp"""
        if not self.is_configured:
            logging.error("WhatsApp service not configured")
            return False

        try:
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                "messaging_product": "whatsapp",
                "to": phone_number,
                "type": "template",
                "template": {
                    "name": "otp_login",
                    "language": {"code": "en_US"},
                    "components": [{
                        "type": "body",
                        "parameters": [{"type": "text", "text": otp_code}]
                    }]
                }
            }
            
            response = requests.post(self.api_url, headers=headers, json=payload)
            
            if response.status_code == 200:
                logging.info(f"OTP sent successfully to {phone_number}")
                return True
            else:
                logging.error(f"Failed to send OTP to {phone_number}: {response.text}")
                return False
                
        except Exception as e:
            logging.error(f"Failed to send OTP to {phone_number}: {e}")
            return False

    def send_password_reset_otp(self, phone_number, otp_code):
        """Send password reset OTP via WhatsApp"""
        if not self.is_configured:
            logging.error("WhatsApp service not configured")
            return False

        try:
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                "messaging_product": "whatsapp",
                "to": phone_number,
                "type": "template",
                "template": {
                    "name": "otp_login",
                    "language": {"code": "en_US"},
                    "components": [{
                        "type": "body",
                        "parameters": [{"type": "text", "text": otp_code}]
                    }]
                }
            }
            
            response = requests.post(self.api_url, headers=headers, json=payload)
            
            if response.status_code == 200:
                logging.info(f"Password reset OTP sent successfully to {phone_number}")
                return True
            else:
                logging.error(f"Failed to send password reset OTP to {phone_number}: {response.text}")
                return False
                
        except Exception as e:
            logging.error(f"Failed to send password reset OTP to {phone_number}: {e}")
            return False

    def get_otp_expiry_time(self):
        """Get OTP expiry time (5 minutes from now)"""
        return datetime.utcnow() + timedelta(minutes=5)

    def is_otp_valid(self, otp_expires_at):
        """Check if OTP is still valid"""
        if not otp_expires_at:
            return False
        return datetime.utcnow() < otp_expires_at