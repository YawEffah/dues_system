from django.db import models
from accounts.models import CustomUser, Department

class Due(models.Model):
    academic_year = models.CharField(max_length=10)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    description = models.TextField(blank=True)
    due_date = models.DateField()
    is_active = models.BooleanField(default=True)
    
    class Meta:
        unique_together = ('academic_year', 'department')
    
    def __str__(self):
        return f"{self.academic_year} - {self.department.name} (₵{self.amount})"

class Payment(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    )
    
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    due = models.ForeignKey(Due, on_delete=models.CASCADE)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    transaction_reference = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    receipt_url = models.URLField(blank=True, null=True)
    verified = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.student} - {self.due} ({self.status})"