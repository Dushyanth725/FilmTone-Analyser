from datetime import datetime, timedelta
import random

class SMSService:
    def __init__(self):
        self.otp_expiry_minutes = 10
    
    def generate_otp(self):
        """Generate a 6-digit OTP"""
        return str(random.randint(100000, 999999))
    
    def get_otp_expiry_time(self):
        """Get OTP expiry time"""
        return datetime.utcnow() + timedelta(minutes=self.otp_expiry_minutes)
    
    def is_otp_valid(self, expires_at):
        """Check if OTP is still valid"""
        if isinstance(expires_at, str):
            expires_at = datetime.fromisoformat(expires_at)
        return datetime.utcnow() <= expires_at
    
    def send_password_reset_otp(self, phone_number, otp_code):
        """Send OTP via SMS (placeholder implementation)"""
        # In a real implementation, this would send an actual SMS
        print(f"Sending OTP {otp_code} to {phone_number}")
        return True

# Create a singleton instance
sms_service = SMSService()