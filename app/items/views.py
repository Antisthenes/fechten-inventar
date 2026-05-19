from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from .forms import AliasFormSet, AliasLookupForm, ItemForm, SignupForm
from .models import Alias, Item


def signup(request):
    if request.user.is_authenticated:
        return redirect(settings.LOGIN_REDIRECT_URL)
    if request.method == "POST":
        form = SignupForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("signup_pending")
    else:
        form = SignupForm()
    return render(request, "registration/signup.html", {"form": form})


def signup_pending(request):
    if request.user.is_authenticated:
        return redirect(settings.LOGIN_REDIRECT_URL)
    return render(request, "registration/signup_pending.html")


@login_required
def item_create(request):
    if request.method == "POST":
        if "_add_alias" in request.POST:
            data = request.POST.copy()
            total_key = "aliases-TOTAL_FORMS"
            try:
                total = int(data.get(total_key, "1"))
            except ValueError:
                total = 1
            data[total_key] = str(total + 1)
            item_form = ItemForm(data)
            alias_formset = AliasFormSet(data, instance=Item())
            return render(
                request,
                "items/item_create.html",
                {
                    "item_form": item_form,
                    "alias_formset": alias_formset,
                    "suppress_errors": True,
                },
            )

        item_form = ItemForm(request.POST)
        alias_formset = AliasFormSet(request.POST, instance=Item())
        if item_form.is_valid() and alias_formset.is_valid():
            with transaction.atomic():
                item = item_form.save()
                canonical_marked = False
                for form in alias_formset.forms:
                    cleaned = getattr(form, "cleaned_data", None) or {}
                    code = (cleaned.get("code") or "").strip().upper()
                    if not code:
                        continue
                    alias = form.save(commit=False)
                    alias.item = item
                    alias.code = code
                    alias.is_canonical = not canonical_marked
                    alias.save()
                    canonical_marked = True
            return redirect("item_detail", pk=item.pk)
    else:
        item_form = ItemForm()
        alias_formset = AliasFormSet(instance=Item())

    return render(
        request,
        "items/item_create.html",
        {"item_form": item_form, "alias_formset": alias_formset},
    )


@login_required
def item_detail(request, pk):
    item = get_object_or_404(Item.objects.prefetch_related("aliases"), pk=pk)
    aliases = list(item.aliases.all())
    canonical = next((a for a in aliases if a.is_canonical), None)
    return render(
        request,
        "items/item_detail.html",
        {"item": item, "aliases": aliases, "canonical": canonical},
    )


@login_required
def item_lookup(request):
    if "code" not in request.GET:
        return render(
            request,
            "items/item_lookup.html",
            {"form": AliasLookupForm(), "not_found": False, "empty_submission": False},
        )

    form = AliasLookupForm(request.GET)
    raw = request.GET.get("code", "")
    normalized = raw.strip().upper()

    if not normalized:
        return render(
            request,
            "items/item_lookup.html",
            {"form": form, "not_found": False, "empty_submission": True},
        )

    hit = (
        Alias.objects.filter(code=normalized).select_related("item").first()
    )
    if hit is not None:
        return redirect("item_detail", pk=hit.item.pk)

    return render(
        request,
        "items/item_lookup.html",
        {"form": form, "not_found": True, "empty_submission": False},
    )
