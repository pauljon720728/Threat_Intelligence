import logging

logger = logging.getLogger(__name__)

async def send_verification_email(email_to: str, otp: str):
    """
    Mock email sending function for development.
    In production, use aiosmtplib, SendGrid, or similar.
    """
    logger.info(f"--- MOCK EMAIL ---")
    logger.info(f"To: {email_to}")
    logger.info(f"Subject: Verify your account")
    logger.info(f"Your verification OTP is: {otp}")
    logger.info(f"------------------")

async def send_password_reset_email(email_to: str, otp: str):
    """
    Mock email sending function for development.
    """
    logger.info(f"--- MOCK EMAIL ---")
    logger.info(f"To: {email_to}")
    logger.info(f"Subject: Password Reset Request")
    logger.info(f"Your password reset OTP is: {otp}")
    logger.info(f"------------------")
