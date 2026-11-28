from django import template
from django.db.models import Count

from ..models import Product

register = template.Library()


@register.simple_tag(takes_context=True)
def sidebar_categories(context):
    """Category list (with product counts) for the slide-out sidebar."""
    active_products = Product.objects.filter(is_active=True)
    counts = dict(
        active_products.exclude(category="")
        .order_by()
        .values_list("category")
        .annotate(n=Count("id"))
    )
    categories = [
        {"value": value, "label": label, "count": counts.get(value, 0)}
        for value, label in Product.Category.choices
    ]

    # Work out which sidebar entry should be highlighted on this page.
    request = context.get("request")
    match = getattr(request, "resolver_match", None)
    active = ""
    if match:
        if match.url_name == "home":
            active = "all"
        elif match.url_name == "category":
            active = match.kwargs.get("category", "")

    return {
        "categories": categories,
        "total": active_products.count(),
        "active": active,
    }
