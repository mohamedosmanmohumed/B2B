from django.db import models
from django.utils import timezone


class ProductCache(models.Model):
    """Standardizes 1688 and Pinduoduo product data"""
    SOURCE_CHOICES = [
        ('1688', '1688'),
        ('pinduoduo', 'Pinduoduo'),
    ]
    
    product_id = models.CharField(max_length=255, unique=True)
    source_platform = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    title_en = models.TextField()
    main_image = models.URLField()
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'product_cache'
        ordering = ['-last_updated']
    
    def __str__(self):
        return f"{self.source_platform} - {self.product_id}"


class ProductVariant(models.Model):
    """Tracks product options like sizes and colors"""
    product = models.ForeignKey(ProductCache, on_delete=models.CASCADE, related_name='variants')
    sku = models.CharField(max_length=255)
    attributes = models.JSONField(default=dict)  # Stores sizes, colors, etc.
    stock = models.IntegerField(default=0)
    
    class Meta:
        db_table = 'product_variant'
        unique_together = ['product', 'sku']
    
    def __str__(self):
        return f"{self.product.product_id} - {self.sku}"


class PriceTier(models.Model):
    """Wholesale bracket ranges for bulk pricing"""
    product = models.ForeignKey(ProductCache, on_delete=models.CASCADE, related_name='price_tiers')
    min_quantity = models.IntegerField()
    price_cny = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        db_table = 'price_tier'
        ordering = ['min_quantity']
    
    def __str__(self):
        return f"{self.product.product_id} - {self.min_quantity}+ @ {self.price_cny} CNY"


class Order(models.Model):
    """Tracks billing and order status"""
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('PROCESSING', 'Processing'),
        ('PAID', 'Paid'),
        ('SHIPPED', 'Shipped'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('ZAAD', 'ZAAD'),
        ('EDAHAB', 'eDahab'),
        ('CARD', 'Card/Bank Transfer'),
    ]
    
    total_usd = models.DecimalField(max_digits=12, decimal_places=2)
    total_slsh = models.DecimalField(max_digits=15, decimal_places=2)
    ussd_string_generated = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'orders'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Order #{self.id} - {self.status} - ${self.total_usd}"
