from django import template

from items.models import Item

register = template.Library()


_CONDITION_LABELS = dict(Item.Condition.choices)


@register.inclusion_tag("items/_condition_badge.html")
def condition_badge(condition):
    """Render the Zustand pill for an Item.Condition value.

    Accepts the raw stored value (``"new"`` / ``"good"`` / ``"fair"`` / ``"poor"``)
    and emits a span with the matching token-driven colour family and the
    German label from the model.
    """
    key = condition or ""
    label = _CONDITION_LABELS.get(key, key)
    return {"condition": key, "label": label}
