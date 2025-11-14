from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import random
import string

class Novel(models.Model):
    title = models.CharField(max_length=20000)
    content = models.TextField()
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    likes = models.PositiveIntegerField(default=0)
    next_part = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='previous_part')

    def __str__(self):
        return self.title


class Comment(models.Model):
    novel = models.ForeignKey(Novel, on_delete=models.CASCADE, related_name='comments')
    name = models.CharField(max_length=100, default="Anonymous")
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} on {self.novel.title}"


class Competition(models.Model):
    title = models.CharField(max_length=255)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    created_at = models.DateTimeField(default=timezone.now)
    description = models.TextField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title


class CompetitionRegistration(models.Model):
    competition = models.ForeignKey(Competition, on_delete=models.CASCADE, related_name="registrations")
    name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    registration_number = models.CharField(max_length=20, unique=True, null=True, blank=True)
    email_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def generate_registration_number(self):
        """Generate random 6-character registration number with letters A-Z and digits 1-9"""
        while True:
            # Mix of uppercase letters A-Z and digits 1-9
            chars = string.ascii_uppercase + '123456789'
            reg_num = ''.join(random.choices(chars, k=6))
            # Check if this registration number already exists
            if not CompetitionRegistration.objects.filter(registration_number=reg_num).exists():
                return reg_num
    
    def __str__(self):
        return f"{self.name} - {self.registration_number or 'PENDING'}"


class CompetitionStory(models.Model):
    # One story per registration (enforced with OneToOneField)
    registration = models.OneToOneField(CompetitionRegistration, on_delete=models.CASCADE, related_name="story")
    title = models.CharField(max_length=250)
    content = models.TextField()
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.registration.registration_number} - {self.title}"


class CompetitionResult(models.Model):
    RESULT_CHOICES = [
        ('winner', 'Winner'),
        ('runner_up', 'Runner Up'),
        ('participant', 'Participant'),
        ('not_selected', 'Not Selected'),
    ]
    
    registration = models.OneToOneField(CompetitionRegistration, on_delete=models.CASCADE, related_name="result")
    position = models.CharField(max_length=20, choices=RESULT_CHOICES)
    prize_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    remarks = models.TextField(blank=True)
    announced_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.registration.registration_number} - {self.get_position_display()}"


class PublicCompetitionStory(models.Model):
    title = models.CharField(max_length=250)
    content = models.TextField()
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    likes = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return f"{self.title} by {self.uploaded_by.username}"


class AdminUpdate(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.title


class AuthorProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='authorprofile'
    )
    bio = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.user.username