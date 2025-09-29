from django import template
from clothes.models import Category, Tag, Brand, WishList

register = template.Library()


@register.simple_tag()
def get_categories():
    return Category.objects.all()


@register.simple_tag()
def get_tags():
    return Tag.objects.all()


@register.simple_tag()
def get_brands():
    return Brand.objects.all()


@register.simple_tag()
def get_sorters():
    return [
        ('title', 'Name (A - Z)'),
        ('-title', 'Name (Z - A)'),
        ('price', 'Price (Low - High)'),
        ('-price', 'Price (High - Low)'),
    ]


@register.simple_tag
def query_transform(request, key, value):
    updated = request.GET.copy()  # Copy the current GET parameters
    updated[key] = value  # Set the new parameter
    return updated.urlencode()  # Return the encoded URL parameters


@register.simple_tag()
def check_wishlist(request, pk):

    return WishList.objects.filter(user=request.user, product_id=pk).exists()

