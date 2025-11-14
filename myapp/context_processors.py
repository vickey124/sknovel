from .models import AdminUpdate

def whats_new_context(request):
    """Context processor to check if there are any admin updates"""
    has_updates = AdminUpdate.objects.filter(is_active=True).exists()
    
    return {
        'has_updates': has_updates
    }

