from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import Q, UniqueConstraint
from django.utils import timezone


class User(AbstractUser):
    email = models.EmailField(unique=True)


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

    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="items")
    size = models.CharField(max_length=50, blank=True)
    condition = models.CharField(max_length=10, choices=Condition.choices, default=Condition.GOOD)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["category", "id"]

    def __str__(self):
        canonical = self.aliases.filter(is_canonical=True).first()
        if canonical is not None:
            return canonical.code
        return f"Item #{self.pk}"


class Alias(models.Model):
    item = models.ForeignKey(Item, on_delete=models.PROTECT, related_name="aliases")
    code = models.CharField(max_length=64, unique=True)
    is_canonical = models.BooleanField(default=False)

    class Meta:
        ordering = ["item", "-is_canonical", "code"]
        constraints = [
            UniqueConstraint(
                fields=["item"],
                condition=Q(is_canonical=True),
                name="one_canonical_alias_per_item",
            )
        ]

    def save(self, *args, **kwargs):
        self.code = (self.code or "").strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.code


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
