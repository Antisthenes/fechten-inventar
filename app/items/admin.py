from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Category, Item, Loan, User

admin.site.register(User, UserAdmin)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "description"]
    search_fields = ["name"]


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "size", "condition", "quantity", "available_quantity"]
    list_filter = ["category", "condition"]
    search_fields = ["name"]


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ["item", "borrower", "loaned_at", "due_date", "returned_at"]
    list_filter = ["returned_at"]
    search_fields = ["item__name", "borrower__username"]
    raw_id_fields = ["item", "borrower"]
