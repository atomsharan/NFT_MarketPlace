from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse

class NFCToken(models.Model):
    CATEGORY_CHOICES = [
        ('art', 'Digital Art'),
        ('collectible', 'Collectible'),
        ('gaming', 'Gaming Asset'),
        ('music', 'Music'),
        ('domain', 'Domain Names'),
        ('other', 'Other'),
    ]
    
    name = models.CharField(max_length=100)
    description = models.TextField()
    image = models.ImageField(upload_to='nfc_tokens/')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='nfc_tokens')
    created_at = models.DateTimeField(auto_now_add=True)
    is_available = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('token_detail', kwargs={'pk': self.pk})

class NFCTransaction(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    token = models.ForeignKey(NFCToken, on_delete=models.CASCADE, related_name='transactions')
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='purchases')
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sales')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    timestamp = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    
    def __str__(self):
        return f"Transaction for {self.token.name} between {self.seller.username} and {self.buyer.username}"

