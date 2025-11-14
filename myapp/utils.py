from django.core.mail import send_mail, EmailMultiAlternatives
from django.conf import settings
import requests
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

def send_registration_email(registration):
    """Send registration number via compact HTML email in Tamil"""
    if not registration.email:
        logger.error(f"No email address for registration {registration.id}")
        return False
        
    subject = f"🎉 பதிவு வெற்றி! - {registration.competition.title}"
    
    # Plain text version
    text_message = f"""
வணக்கம் {registration.name},

உங்கள் போட்டி பதிவு வெற்றிகரமாக முடிந்தது!

போட்டி: {registration.competition.title}
உங்கள் பதிவு எண்: {registration.registration_number}

நன்றி,
சிவகிருஷ்டிகை நாவல் தளம்
"""
    
    # Compact HTML version with minimal spacing
    html_message = f"""
<!DOCTYPE html>
<html><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>பதிவு வெற்றி</title></head>
<body style="margin:0;padding:10px;font-family:Arial,sans-serif;background:#667eea;">
<div style="max-width:500px;margin:0 auto;background:white;border-radius:10px;overflow:hidden;box-shadow:0 5px 15px rgba(0,0,0,0.2);">
<div style="background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);padding:20px;text-align:center;color:white;">
<h1 style="margin:0;font-size:24px;font-weight:bold;">🎉 பதிவு வெற்றி!</h1>
<p style="margin:5px 0 0 0;font-size:14px;opacity:0.9;">சிவகிருஷ்டிகை நாவல் தளம்</p>
</div>
<div style="padding:20px;">
<h2 style="color:#2c3e50;margin:0 0 15px 0;font-size:20px;">வணக்கம் {registration.name},</h2>
<p style="color:#34495e;font-size:16px;margin:0 0 15px 0;">வாழ்த்துக்கள்! உங்கள் போட்டி பதிவு வெற்றிகரமாக முடிந்தது.</p>
<div style="background:linear-gradient(135deg,#f093fb 0%,#f5576c 100%);padding:15px;border-radius:8px;text-align:center;margin:15px 0;">
<h3 style="color:white;margin:0 0 8px 0;font-size:16px;">உங்கள் பதிவு எண்</h3>
<div style="background:rgba(255,255,255,0.2);padding:10px;border-radius:5px;border:2px dashed white;">
<span style="color:white;font-size:28px;font-weight:bold;letter-spacing:2px;">{registration.registration_number}</span>
</div>
</div>
<div style="background:#f8f9fa;padding:15px;border-radius:8px;border-left:4px solid #667eea;margin:15px 0;">
<h3 style="color:#2c3e50;margin:0 0 10px 0;font-size:18px;">பதிவு விவரங்கள்</h3>
<div style="margin:5px 0;"><span style="color:#7f8c8d;font-weight:bold;">🏆 போட்டி:</span> <span style="color:#2c3e50;font-weight:bold;">{registration.competition.title}</span></div>
<div style="margin:5px 0;"><span style="color:#7f8c8d;font-weight:bold;">📞 தொலைபேசி:</span> <span style="color:#2c3e50;">{registration.phone}</span></div>
<div style="margin:5px 0;"><span style="color:#7f8c8d;font-weight:bold;">📅 பதிவு தேதி:</span> <span style="color:#2c3e50;">{registration.created_at.strftime('%B %d, %Y')}</span></div>
</div>
<div style="background:#fff3cd;border:1px solid #ffeaa7;padding:15px;border-radius:8px;margin:15px 0;">
<h4 style="color:#856404;margin:0 0 8px 0;font-size:14px;">⚠️ முக்கியமான குறிப்பு:</h4>
<p style="color:#856404;margin:0;font-size:14px;">இந்த பதிவு எண்ணை பாதுகாப்பாக வைத்துக் கொள்ளுங்கள். கதை பதிவேற்ற இது தேவை.</p>
</div>
<div style="background:#e8f5e8;padding:15px;border-radius:8px;border-left:4px solid #28a745;">
<h4 style="color:#155724;margin:0 0 8px 0;font-size:14px;">📝 அடுத்த படிகள்:</h4>
<p style="color:#155724;margin:0;font-size:14px;">1. இந்த எண்ணைப் பயன்படுத்தி கதை பதிவேற்றுங்கள்<br>2. போட்டி விதிமுறைகளை பின்பற்றுங்கள்<br>3. சந்தேகங்களுக்கு எங்களை தொடர்பு கொள்ளுங்கள்</p>
</div>
</div>
<div style="background:#2c3e50;padding:15px;text-align:center;color:white;">
<p style="margin:0;font-size:16px;font-weight:bold;">🌟 சிவகிருஷ்டிகை நாவல் தளம் 🌟</p>
<p style="margin:5px 0 0 0;opacity:0.8;font-size:12px;">தமிழ் இலக்கியத்தின் புதிய அத்தியாயம்</p>
</div>
</div>
</body>
</html>
"""
    
    try:
        # Create email with both text and HTML versions
        email = EmailMultiAlternatives(
            subject,
            text_message,
            settings.DEFAULT_FROM_EMAIL,
            [registration.email]
        )
        email.attach_alternative(html_message, "text/html")
        result = email.send()
        
        logger.info(f"Compact HTML email sent successfully to {registration.email}. Result: {result}")
        return result > 0
    except Exception as e:
        logger.error(f"Email sending failed to {registration.email}: {str(e)}")
        print(f"Email sending failed to {registration.email}: {str(e)}")
        return False

def send_sms_notification(registration):
    """Send SMS notification (placeholder for SMS service)"""
    if not registration.phone:
        logger.error(f"No phone number for registration {registration.id}")
        return False
        
    message = f"போட்டி பதிவு எண்: {registration.registration_number}. {registration.competition.title} போட்டியில் பங்கேற்க இந்த எண்ணைப் பயன்படுத்துங்கள்."
    
    try:
        # Placeholder for SMS API call
        # You can integrate with services like Twilio, TextLocal, etc.
        logger.info(f"SMS notification prepared for {registration.phone}: {message}")
        print(f"SMS notification prepared for {registration.phone}: {message}")
        return True
    except Exception as e:
        logger.error(f"SMS preparation failed: {str(e)}")
        print(f"SMS preparation failed: {str(e)}")
        return False