
import random
from datetime import datetime, timedelta, timezone
import jwt
from email.message import EmailMessage
import smtplib

from app.core.config import settings

EMAIL_VERIFICATION_TEMPLATE = "Your email verification code is {}.\n Please enter this code to verify your email."

def create_reset_token(email: str):
    payload = {
        "sub": email,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30)  # Token expires in 30 minutes
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")

def send_email(to_email: str, subject: str, msg: str):
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = settings.FROM_EMAIL 
    message["To"] = to_email
    message.set_content(msg)

    return True

    with smtplib.SMTP("smtp.gmail.com", 587) as server:  # Replace with your SMTP
        server.starttls()
        server.login(settings.FROM_EMAIL, settings.FROM_EMAIL_PASSWORD)  # Replace credentials
        server.send_message(message)

def generate_otp():
    return str(random.randint(100000, 999999))  # 6-digit OTP

def create_otp_token(email: str, otp: str):
    payload = {
        "email": email,
        "otp": otp,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=10)  # OTP expires in 10 mins
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")


def send_email_otp(email: str, msg: str = None):
    otp = generate_otp()
    token = create_otp_token(email, otp)
    msg = EMAIL_VERIFICATION_TEMPLATE.format(otp)
    send_email(email, "Verify Your Email", msg)  # Email the OTP to the user
    return {"message": "OTP sent!", "otp_token": token}  # Send token to frontend

def verify_email_otp(otp: str, otp_token: str):
    try:
        payload = jwt.decode(otp_token, settings.SECRET_KEY, algorithms=["HS256"])
        if payload["otp"] != otp:
            return {"status": False, "message": "Invalid OTP"}
        return {"status": True, "email": payload["sub"], "message": "OTP verified successfully!"}
    except jwt.ExpiredSignatureError:
        return {"status": False, "message": "OTP Expired"}
    except jwt.InvalidTokenError:
        return {"status": False, "message": "Invalid Token"}

def verify_reset_token(token: str):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        return {"status": True, "email": payload["sub"]}
    except jwt.ExpiredSignatureError:
        return {"status": False, "message": "Token Expired"}
    except jwt.InvalidTokenError:
        return {"status": False, "message": "Invalid Token"}


