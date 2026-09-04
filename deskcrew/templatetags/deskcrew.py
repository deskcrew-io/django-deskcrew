from django import template
from django.utils.safestring import mark_safe

from deskcrew.widget import build_tag

register = template.Library()


@register.simple_tag
def deskcrew_widget():
    """{% load deskcrew %} ... {% deskcrew_widget %} just before </body> in your base template."""
    return mark_safe(build_tag())  # values are validated and escaped in build_tag
