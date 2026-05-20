from django import template

register = template.Library()

@register.simple_tag
def is_selected(request_value, compare_value):
    return 'selected' if str(request_value) == str(compare_value) else ''