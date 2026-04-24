from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    pass


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Item(models.Model):
    class Condition(models.TextChoices):
        NEW = "new", "Neu"
        GOOD = "good", "Gut"
        FAIR = "fair", "Akzeptabel"
        POOR = "poor", "Schlecht"

    name = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="items")
    size = models.CharField(max_length=50, blank=True)
    condition = models.CharField(max_length=10, choices=Condition.choices, default=Condition.GOOD)
    quantity = models.PositiveIntegerField(default=1)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["category", "name"]

    def __str__(self):
        size_str = f" ({self.size})" if self.size else ""
        return f"{self.name}{size_str}"

    @property
    def active_loans_count(self):
        return self.loans.filter(returned_at__isnull=True).count()

    @property
    def available_quantity(self):
        return self.quantity - self.active_loans_count


class Loan(models.Model):
    item = models.ForeignKey(Item, on_delete=models.PROTECT, related_name="loans")
    borrower = models.ForeignKey(
        "items.User", on_delete=models.PROTECT, related_name="loans"
    )
    loaned_at = models.DateTimeField(default=timezone.now)
    due_date = models.DateField(null=True, blank=True)
    returned_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-loaned_at"]

    def __str__(self):
        return f"{self.item} → {self.borrower} ({self.loaned_at.date()})"

    @property
    def is_active(self):
        return self.returned_at is None

    def mark_returned(self):
        self.returned_at = timezone.now()
        self.save(update_fields=["returned_at"])
