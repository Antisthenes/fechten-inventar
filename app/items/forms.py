from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.exceptions import ValidationError
from django.forms.models import BaseInlineFormSet, inlineformset_factory

from .models import Alias, Item, User

INPUT_CLASSES = (
    "block w-full rounded border-2 border-gray-300 px-4 min-h-touch-comfy "
    "focus:outline-none focus:border-primary-600 focus:ring-2 focus:ring-primary-500"
)

# Code inputs are hero-sized (72 px), monospace, uppercase — promoted because
# the alias code is the identifier the user reads off a piece of gear, and on
# a phone in a busy gym it must be the screen's clear focal point.
CODE_INPUT_CLASSES = (
    "block w-full rounded border-2 border-gray-300 px-4 min-h-touch-hero "
    "font-mono text-2xl font-semibold tracking-wider uppercase "
    "focus:outline-none focus:border-primary-600 focus:ring-2 focus:ring-primary-500"
)


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ["category", "size", "condition", "notes"]
        labels = {
            "category": "Kategorie",
            "size": "Größe",
            "condition": "Zustand",
            "notes": "Notizen",
        }
        widgets = {
            "category": forms.Select(attrs={"class": INPUT_CLASSES}),
            "size": forms.TextInput(attrs={"class": INPUT_CLASSES}),
            "condition": forms.Select(attrs={"class": INPUT_CLASSES}),
            "notes": forms.Textarea(attrs={"class": INPUT_CLASSES, "rows": 3}),
        }


class AliasBaseInlineFormSet(BaseInlineFormSet):
    """Collision-aware formset for Alias rows.

    Reads codes from form.data so collision messages still surface even
    when the field's unique check has stripped `code` from cleaned_data.
    """

    def clean(self):
        try:
            super().clean()
        except ValidationError:
            # super().clean() raises when validate_unique detects within-
            # formset duplicates. Swallow it so our richer per-form errors
            # below can attach; the formset remains invalid via those errors.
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

        if not rows:
            # The factory's min_num=1 + validate_min=True already emits the
            # canonical "at least 1" error; nothing more to do here.
            return

        seen = {}
        for form, code in rows:
            if code in seen:
                form.add_error("code", f"'{code}' ist mehrfach im Formular angegeben.")
            else:
                seen[code] = form

        codes = list({c for _, c in rows})
        colliding_qs = Alias.objects.filter(code__in=codes).select_related("item")
        if self.instance.pk is not None:
            colliding_qs = colliding_qs.exclude(item=self.instance)
        for hit in colliding_qs:
            for form, code in rows:
                if code == hit.code:
                    form.add_error(
                        "code",
                        f"'{hit.code}' ist bereits ein Code für {hit.item}.",
                    )


AliasFormSet = inlineformset_factory(
    Item,
    Alias,
    fields=["code"],
    formset=AliasBaseInlineFormSet,
    min_num=1,
    extra=0,
    validate_min=True,
    can_delete=False,
    widgets={"code": forms.TextInput(attrs={"class": INPUT_CLASSES})},
)


class SignupForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("email", "first_name", "last_name")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("email", "first_name", "last_name"):
            self.fields[name].required = True
        self.fields["email"].label = "E-Mail"
        self.fields["first_name"].label = "Vorname"
        self.fields["last_name"].label = "Nachname"
        self.fields["password1"].label = "Passwort"
        self.fields["password2"].label = "Passwort (Wiederholung)"
        for field in self.fields.values():
            field.widget.attrs["class"] = INPUT_CLASSES

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = user.email[:150]
        user.is_active = False
        if commit:
            user.save()
        return user


class EmailAuthenticationForm(AuthenticationForm):
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": (
            "Please enter a correct E-Mail and password. "
            "Note that both fields may be case-sensitive."
        ),
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "E-Mail"
        self.fields["password"].label = "Passwort"
        self.fields["username"].widget.attrs["class"] = INPUT_CLASSES
        self.fields["password"].widget.attrs["class"] = INPUT_CLASSES


class AliasLookupForm(forms.Form):
    code = forms.CharField(
        max_length=64,
        label="Code",
        widget=forms.TextInput(
            attrs={
                "class": CODE_INPUT_CLASSES,
                "autofocus": "autofocus",
                "autocomplete": "off",
                "autocapitalize": "characters",
                "spellcheck": "false",
                "inputmode": "text",
            }
        ),
    )
