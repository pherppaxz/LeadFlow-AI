from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    linkedin_token = models.TextField(blank=True, null=True)
    x_token = models.TextField(blank=True, null=True)
    plan = models.CharField(max_length=50, default='free')
    credits_remaining = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.user.username}'s profile"

# Automatically create/save UserProfile when User is created/saved
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()
    else:
        UserProfile.objects.create(user=instance)


class Lead(models.Model):
    SOURCE_CHOICES = [
        ('linkedin', 'LinkedIn'),
        ('x', 'X/Twitter'),
        ('other', 'Other'),
    ]

    source = models.CharField(max_length=50, choices=SOURCE_CHOICES, default='linkedin', db_index=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    company = models.CharField(max_length=255, blank=True, null=True)
    title = models.CharField(max_length=255, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    signal_text = models.TextField()
    confidence_score = models.FloatField(blank=True, null=True, db_index=True)
    contacted = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    def __str__(self):
        return f"{self.name or 'Unknown'} ({self.company or 'No Company'}) - {self.source}"


class Subscription(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('trialing', 'Trialing'),
        ('past_due', 'Past Due'),
        ('canceled', 'Canceled'),
        ('inactive', 'Inactive'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='subscription')
    stripe_customer_id = models.CharField(max_length=255, blank=True, null=True, db_index=True)
    stripe_subscription_id = models.CharField(max_length=255, blank=True, null=True, db_index=True)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='inactive', db_index=True)
    credits_per_month = models.IntegerField(default=0)
    current_period_end = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.status}"


class CreditTransaction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='credit_transactions')
    amount = models.IntegerField()  # e.g., -1 for lead enrichment, +500 for monthly refresh/purchase
    description = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    def __str__(self):
        return f"{self.user.username}: {self.amount} ({self.description})"
