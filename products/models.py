# products/models.py
import uuid
from django.db import models

class Product(models.Model):
    # Override the default auto-incrementing integer ID with a UUID
    id = models.UUIDField(
        primary_key=True, 
        default=uuid.uuid4, 
        editable=False # Prevents this from being modified in forms/admin
    )
    
    name = models.CharField(max_length=255)
    
    # Use DecimalField for currency to avoid floating-point math errors
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Use PositiveIntegerField so inventory can't drop below zero natively
    quantity = models.PositiveIntegerField(default=0)
    
    # Timestamps are always good practice for record keeping
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} (ID: {self.id})"