import time
import logging
from django.core.mail import send_mail
from django.core.cache import cache
from django.conf import settings
from functools import wraps

logger = logging.getLogger(__name__)

def email_rate_limit(func):
    """Decorator to rate limit email sending"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        # Get email from args or kwargs
        email = None
        if args and len(args) > 0:
            if hasattr(args[0], 'email'):
                email = args[0].email
        
        if not email and 'email' in kwargs:
            email = kwargs['email']
        
        if email:
            # Check rate limits
            minute_key = f"email_rate_minute_{email}"
            hour_key = f"email_rate_hour_{email}"
            day_key = f"email_rate_day_{email}"
            
            minute_count = cache.get(minute_key, 0)
            hour_count = cache.get(hour_key, 0)
            day_count = cache.get(day_key, 0)
            
            rate_limits = getattr(settings, 'EMAIL_RATE_LIMIT', {
                'per_minute': 10,
                'per_hour': 100,
                'per_day': 500
            })
            
            if minute_count >= rate_limits['per_minute']:
                logger.warning(f"Email rate limit exceeded for {email} (per minute)")
                return False
            
            if hour_count >= rate_limits['per_hour']:
                logger.warning(f"Email rate limit exceeded for {email} (per hour)")
                return False
            
            if day_count >= rate_limits['per_day']:
                logger.warning(f"Email rate limit exceeded for {email} (per day)")
                return False
            
            # Increment counters
            cache.set(minute_key, minute_count + 1, 60)
            cache.set(hour_key, hour_count + 1, 3600)
            cache.set(day_key, day_count + 1, 86400)
        
        return func(*args, **kwargs)
    return wrapper


@email_rate_limit
def send_protected_email(subject, message, from_email, recipient_list, fail_silently=False):
    """Send email with rate limiting and error handling"""
    try:
        return send_mail(
            subject=subject,
            message=message,
            from_email=from_email,
            recipient_list=recipient_list,
            fail_silently=fail_silently
        )
    except Exception as e:
        logger.error(f"Email sending failed: {str(e)}")
        if not fail_silently:
            raise
        return False


def validate_email_domain(email):
    """Validate email domain against blacklist"""
    blacklisted_domains = [
        'test.com', 'fake.com', 'example.com', 'temp.com', '123.com',
        'tempmail.com', '10minutemail.com', 'guerrillamail.com',
        'mailinator.com', 'throwaway.email'
    ]
    
    domain = email.split('@')[1].lower()
    return domain not in blacklisted_domains


def is_email_format_valid(email):
    """Validate email format"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None