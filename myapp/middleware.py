import time
from django.core.cache import cache
from django.http import HttpResponse
from django.utils.deprecation import MiddlewareMixin
from django.contrib.auth.models import AnonymousUser

class RateLimitMiddleware(MiddlewareMixin):
    """Rate limiting middleware for email protection and general requests"""
    
    def process_request(self, request):
        # Get client IP
        ip = self.get_client_ip(request)
        
        # Rate limit for general requests
        if self.is_rate_limited(ip, 'general', 100, 60):  # 100 requests per minute
            response = HttpResponse("Too many requests. Please try again later.", status=429)
            return response
        
        # Special rate limiting for email-related endpoints (exclude upload)
        email_paths = ['/signup/', '/forgot-password/']
        if request.path == '/competition/' and request.method == 'POST':
            # Only rate limit competition registration, not story upload
            if self.is_rate_limited(ip, 'email', 10, 60):
                response = HttpResponse("Too many email requests. Please try again later.", status=429)
                return response
        elif any(path in request.path for path in email_paths):
            if self.is_rate_limited(ip, 'email', 10, 60):
                response = HttpResponse("Too many email requests. Please try again later.", status=429)
                return response
        
        return None
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def is_rate_limited(self, ip, action, limit, window):
        cache_key = f"rate_limit_{action}_{ip}"
        current_requests = cache.get(cache_key, 0)
        
        if current_requests >= limit:
            return True
        
        cache.set(cache_key, current_requests + 1, window)
        return False


class SecurityMiddleware(MiddlewareMixin):
    """Enhanced security middleware"""
    
    def process_response(self, request, response):
        # Add security headers
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        return response


class PerformanceMiddleware(MiddlewareMixin):
    """Performance optimization middleware"""
    
    def process_request(self, request):
        request.start_time = time.time()
    
    def process_response(self, request, response):
        # Add performance headers
        if hasattr(request, 'start_time'):
            duration = time.time() - request.start_time
            response['X-Response-Time'] = f"{duration:.3f}s"
        
        # Enable compression
        if 'gzip' in request.META.get('HTTP_ACCEPT_ENCODING', ''):
            response['Vary'] = 'Accept-Encoding'
        
        return response