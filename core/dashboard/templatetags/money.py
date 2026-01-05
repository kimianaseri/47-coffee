from django import template

register = template.Library()

PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

@register.filter
def toman(value):
    """
    1234567 -> ۱٬۲۳۴٬۵۶۷ تومان
    """
    try:
        value = int(value)
        formatted = f"{value:,}"
        formatted = formatted.replace(",", "٬")
        formatted = formatted.translate(PERSIAN_DIGITS)
        return f"{formatted} تومان"
    except Exception:
        return value


@register.filter
def comma(value):
    """
    1234567 -> 1,234,567
    """
    try:
        return f"{int(value):,}"
    except Exception:
        return value
