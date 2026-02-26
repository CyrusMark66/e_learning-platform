from django import template

register = template.Library()

@register.filter
def dict_get(d, key):
    """Returns the value of a dict for the given key."""
    if isinstance(d, dict):
        return d.get(key)
    return None