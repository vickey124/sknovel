from django.contrib import admin
from .models import Novel, Competition, CompetitionRegistration, CompetitionStory, CompetitionResult, AdminUpdate
from django.contrib import messages
import logging

logger = logging.getLogger(__name__)


@admin.register(Novel)
class NovelAdmin(admin.ModelAdmin):
    list_display = ('title', 'uploaded_by', 'uploaded_at')
    search_fields = ('title', 'uploaded_by__username')
    list_filter = ('uploaded_at',)


class CompetitionRegistrationInline(admin.TabularInline):
    model = CompetitionRegistration
    extra = 0
    readonly_fields = ('created_at', 'registration_number')


@admin.register(Competition)
class CompetitionAdmin(admin.ModelAdmin):
    fields = ('title', 'start_date', 'end_date', 'description', 'is_active')
    list_display = ('title', 'start_date', 'end_date', 'is_active')
    inlines = [CompetitionRegistrationInline]


@admin.register(CompetitionRegistration)
class CompetitionRegistrationAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'competition', 'registration_number', 'email_sent', 'created_at')
    search_fields = ('name', 'email', 'registration_number')
    list_filter = ('competition', 'email_sent', 'created_at')

    actions = ['assign_registration_numbers', 'send_email_manually']

    def assign_registration_numbers(self, request, queryset):
        """
        Admin action: assign unique registration numbers and send beautiful HTML emails
        """
        assigned = 0
        email_success = 0
        email_failed = 0
        
        for reg in queryset:
            if not reg.registration_number:
                # Generate registration number
                reg.registration_number = reg.generate_registration_number()
                reg.save()
                
                # Send beautiful HTML email
                try:
                    from .utils import send_registration_email
                    result = send_registration_email(reg)
                    
                    if result:
                        reg.email_sent = True
                        reg.save()
                        email_success += 1
                    else:
                        email_failed += 1
                        
                except Exception as e:
                    email_failed += 1
                    print(f"Email failed for {reg.email}: {str(e)}")
                
                assigned += 1
        
        # Show results
        if assigned > 0:
            self.message_user(request, f"Processed {assigned} registrations. Beautiful emails sent: {email_success}, Failed: {email_failed}")
        else:
            self.message_user(request, "No registrations needed processing.")
    assign_registration_numbers.short_description = "Approve and send beautiful registration emails"
    
    def send_email_manually(self, request, queryset):
        """
        Manual beautiful HTML email sending for registrations that already have registration numbers
        """
        email_success = 0
        email_failed = 0
        
        for reg in queryset:
            if reg.registration_number:  # Only send if registration number exists
                try:
                    from .utils import send_registration_email
                    result = send_registration_email(reg)
                    
                    if result:
                        reg.email_sent = True
                        reg.save()
                        email_success += 1
                        print(f"Beautiful HTML email sent to {reg.email}")
                    else:
                        email_failed += 1
                        
                except Exception as e:
                    email_failed += 1
                    print(f"Email failed for {reg.email}: {str(e)}")
        
        # Show results
        self.message_user(request, f"Manual beautiful email sending: Success: {email_success}, Failed: {email_failed}")
    send_email_manually.short_description = "Send beautiful registration emails manually"


@admin.register(CompetitionStory)
class CompetitionStoryAdmin(admin.ModelAdmin):
    list_display = ('registration', 'title', 'uploaded_at')
    search_fields = ('title', 'registration__registration_number', 'registration__name')


@admin.register(CompetitionResult)
class CompetitionResultAdmin(admin.ModelAdmin):
    list_display = ('registration', 'position', 'prize_amount', 'announced_at')
    list_filter = ('position', 'announced_at')
    search_fields = ('registration__registration_number', 'registration__name')
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('registration', 'registration__competition')


@admin.register(AdminUpdate)
class AdminUpdateAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at', 'is_active')
    list_filter = ('is_active', 'created_at')
    search_fields = ('title', 'content')



