from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.core.exceptions import ValidationError
from django.forms.models import BaseInlineFormSet

from .models import Alias, Category, Item, Loan, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    # Convention: when adding a user via this admin, set username to the
    # user's email. The public signup flow auto-syncs them; admin-created
    # users (e.g. first-deploy bootstrap) are not auto-synced.
    list_display = (
        "email",
        "first_name",
        "last_name",
        "is_active",
        "is_staff",
        "date_joined",
    )
    list_filter = ("is_active", "is_staff", "is_superuser", "groups")
    ordering = ("-date_joined",)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "description"]
    search_fields = ["name"]


class AliasInlineFormSet(BaseInlineFormSet):
    def clean(self):
        try:
            super().clean()
        except ValidationError:
            pass

        rows = []
        for form in self.forms:
            cleaned = getattr(form, "cleaned_data", None) or {}
            if cleaned.get("DELETE", False):
                continue
            if not form.is_bound:
                continue
            raw = form.data.get(form.add_prefix("code"), "")
            code = raw.strip().upper()
            if not code:
                continue
            rows.append((form, code))

        seen = {}
        for form, code in rows:
            if code in seen:
                form.add_error("code", f"'{code}' is already an alias in this form.")
            else:
                seen[code] = form

        codes = [c for _, c in rows]
        if codes:
            colliding = (
                Alias.objects.filter(code__in=codes)
                .exclude(item=self.instance)
                .select_related("item")
            )
            for hit in colliding:
                for form, code in rows:
                    if code == hit.code:
                        form.add_error(
                            "code",
                            f"'{hit.code}' is already an alias for {hit.item}.",
                        )


class AliasInline(admin.TabularInline):
    model = Alias
    extra = 1
    fields = ["code", "is_canonical"]
    formset = AliasInlineFormSet


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ["canonical_code", "category", "size", "condition"]
    list_filter = ["category", "condition"]
    search_fields = ["aliases__code"]
    inlines = [AliasInline]

    def canonical_code(self, obj):
        return (
            obj.aliases.filter(is_canonical=True)
            .values_list("code", flat=True)
            .first()
            or ""
        )


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ["item", "borrower", "loaned_at", "due_date", "returned_at"]
    list_filter = ["returned_at"]
    search_fields = ["item__aliases__code", "borrower__username"]
    raw_id_fields = ["item", "borrower"]
