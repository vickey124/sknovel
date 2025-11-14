import time
import hashlib
from django.core.cache import cache
from django.http import HttpResponse
from django.utils.deprecation import MiddlewareMixin
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.contrib import messages

class LoginSecurityMiddleware(MiddlewareMixin):
    """Enhanced login security with brute force protection"""
    
    def process_request(self, request):
        if request.path == '/login/' and request.method == 'POST':
            ip = self.get_client_ip(request)
            username = request.POST.get('username', '')
            
            # Check for brute force attempts
            if self.is_brute_force_attack(ip, username):
                return HttpResponse("Account temporarily locked due to multiple failed login attempts. Please try again later.", status=429)
        
        return None
    
    def process_response(self, request, response):
        # Track failed login attempts
        if request.path == '/login/' and request.method == 'POST':
            if hasattr(response, 'context_data') and 'error' in str(response.content):
                ip = self.get_client_ip(request)
                username = request.POST.get('username', '')
                self.record_failed_attempt(ip, username)
        
        return response
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def is_brute_force_attack(self, ip, username):
        ip_key = f"login_attempts_ip_{ip}"
        user_key = f"login_attempts_user_{username}"
        
        ip_attempts = cache.get(ip_key, 0)
        user_attempts = cache.get(user_key, 0)
        
        return ip_attempts >= 5 or user_attempts >= 3
    
    def record_failed_attempt(self, ip, username):
        ip_key = f"login_attempts_ip_{ip}"
        user_key = f"login_attempts_user_{username}"
        
        ip_attempts = cache.get(ip_key, 0) + 1
        user_attempts = cache.get(user_key, 0) + 1
        
        cache.set(ip_key, ip_attempts, 1800)  # 30 minutes
        cache.set(user_key, user_attempts, 1800)


class SessionSecurityMiddleware(MiddlewareMixin):
    """Enhanced session security"""
    
    def process_request(self, request):
        if hasattr(request, 'user') and request.user.is_authenticated:
            # Check for session hijacking
            if self.detect_session_hijacking(request):
                logout(request)
                messages.error(request, "Security alert: Session terminated for your protection.")
                return redirect('login')
            
            # Update session security markers
            self.update_session_security(request)
        
        return None
    
    def detect_session_hijacking(self, request):
        session = request.session
        current_ip = self.get_client_ip(request)
        current_ua = request.META.get('HTTP_USER_AGENT', '')
        
        stored_ip = session.get('security_ip')
        stored_ua = session.get('security_ua')
        
        if stored_ip and stored_ua:
            if stored_ip != current_ip or stored_ua != current_ua:
                return True
        
        return False
    
    def update_session_security(self, request):
        request.session['security_ip'] = self.get_client_ip(request)
        request.session['security_ua'] = request.META.get('HTTP_USER_AGENT', '')
        request.session['last_activity'] = time.time()
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class SQLInjectionProtectionMiddleware(MiddlewareMixin):
    """Protection against SQL injection attacks"""
    
    def process_request(self, request):
        # Check for SQL injection patterns
        suspicious_patterns = [
            'union select', 'drop table', 'delete from', 'insert into',
            'update set', 'exec(', 'execute(', 'sp_', 'xp_',
            'script>', '<iframe', 'javascript:', 'vbscript:',
            'onload=', 'onerror=', 'onclick='
        ]
        
        # Check GET parameters
        for key, value in request.GET.items():
            if self.contains_suspicious_content(value, suspicious_patterns):
                return HttpResponse("Suspicious request detected", status=400)
        
        # Check POST parameters
        for key, value in request.POST.items():
            if self.contains_suspicious_content(value, suspicious_patterns):
                return HttpResponse("Suspicious request detected", status=400)
        
        return None
    
    def contains_suspicious_content(self, content, patterns):
        content_lower = content.lower()
        return any(pattern in content_lower for pattern in patterns)