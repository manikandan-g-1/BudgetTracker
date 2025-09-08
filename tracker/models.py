from django.db import models
from django.contrib.auth.models import User

class Income(models.Model):
    CATEGORY_CHOICES = [
        ('salary', 'Salary'),
        ('business', 'Business'),
        ('investments', 'Investments'),
        ('freelance', 'Freelance'),
        ('other', 'Other'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.FloatField()
    date = models.DateField()
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES, default='salary')
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} Income: {self.amount} on {self.date}"


class Expense(models.Model):
    CATEGORY_CHOICES = [
        ('food', 'Food'),
        ('transport', 'Transport'),
        ('entertainment', 'Entertainment'),
        ('utilities', 'Utilities'),
        ('health', 'Health'),
        ('education', 'Education'),
        ('other', 'Other'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.FloatField()
    date = models.DateField()
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES)
    description = models.TextField(blank=True, null=True)
    fixed = models.BooleanField(default=False)  # Fixed or adhoc expense

    def __str__(self):
        return f"{self.user.username} Expense: {self.amount} on {self.date}"


class Budget(models.Model):
    CATEGORY_CHOICES = [
        ('food', 'Food'),
        ('transport', 'Transport'),
        ('entertainment', 'Entertainment'),
        ('utilities', 'Utilities'),
        ('health', 'Health'),
        ('education', 'Education'),
        ('other', 'Other'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES)
    limit_amount = models.FloatField()

    def __str__(self):
        return f"{self.user.username} Budget {self.category}: {self.limit_amount}"


class EMI(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.FloatField()
    start_date = models.DateField()
    end_date = models.DateField()
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} EMI: {self.amount} from {self.start_date} to {self.end_date}"
