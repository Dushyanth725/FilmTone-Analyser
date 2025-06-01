import os
import random
import logging
from twilio.rest import Client
from datetime import datetime, timedelta

class SMSService:
    def __init__(self):
        self.account_sid = os.environ.get('TWILIO_ACCOUNT_SID')
        self.auth_token = os.environ.get('TWILIO_AUTH_TOKEN')
        self.phone_number = os.environ.get('TWILIO_PHONE_NUMBER')
        
        if not all([self.account_sid, self.auth_token, self.phone_number]):
            logging.warning("Twilio credentials not fully configured")
            self.client = None
        else:
            self.client = Client(self.account_sid, self.auth_token)
            logging.info("SMS Service initialized successfully")

    def generate_otp(self):
        """Generate a 6-digit OTP code"""
        return f"{random.randint(100000, 999999)}"

    def send_otp(self, phone_number, otp_code):
        """Send OTP via SMS"""
        if not self.client:
            logging.error("SMS service not configured")
            return False

        try:
            message_body = f"Your ROLLIT verification code is: {otp_code}. This code expires in 10 minutes."
            
            message = self.client.messages.create(
                body=message_body,
                from_=self.phone_number,
                to=phone_number
            )
            
            logging.info(f"OTP sent successfully to {phone_number}, SID: {message.sid}")
            return True
            
        except Exception as e:
            logging.error(f"Failed to send OTP to {phone_number}: {e}")
            return False

    def send_password_reset_otp(self, phone_number, otp_code):
        """Send password reset OTP via SMS"""
        if not self.client:
            logging.error("SMS service not configured")
            return False

        try:
            message_body = f"Your ROLLIT password reset code is: {otp_code}. This code expires in 10 minutes."
            
            message = self.client.messages.create(
                body=message_body,
                from_=self.phone_number,
                to=phone_number
            )
            
            logging.info(f"Password reset OTP sent successfully to {phone_number}, SID: {message.sid}")
            return True
            
        except Exception as e:
            logging.error(f"Failed to send password reset OTP to {phone_number}: {e}")
            return False

    def get_otp_expiry_time(self):
        """Get OTP expiry time (10 minutes from now)"""
        return datetime.utcnow() + timedelta(minutes=10)

    def is_otp_valid(self, otp_expires_at):
        """Check if OTP is still valid"""
        if not otp_expires_at:
            return False
        return datetime.utcnow() < otp_expires_at