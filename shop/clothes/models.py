from datetime import timedelta

from PIL.ImageEnhance import Color
from django.contrib.auth.models import User
from django.utils import timezone

from django.db import models
from colorfield.fields import ColorField


class Category(models.Model):
    title = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.title


class Tag(models.Model):
    title = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.title


class Brand(models.Model):
    title = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.title


class Product(models.Model):
    STATUS_CHOICES = [
        ('new', 'New'),
        ('sold', 'Sold'),
        ('for_sale', 'Sale'),
    ]

    title = models.CharField(max_length=255)
    slug = models.SlugField(blank=True, null=True)
    short_description = models.TextField(default='Short description')
    description = models.TextField(default='Main description')
    information = models.TextField(default='Additional info')
    price = models.DecimalField(max_digits=6, decimal_places=2)
    discount = models.IntegerField(verbose_name='Discount price')
    available = models.BooleanField(default=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    tags = models.ManyToManyField(Tag)
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE)
    sku = models.CharField(max_length=255, blank=True, null=True)
    sales = models.IntegerField(default=0, verbose_name='Sales quantity')
    created_at = models.DateTimeField(default=timezone.now)
    in_stock = models.IntegerField(default=10)



    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='for_sale',
        verbose_name="Status"
    )

    def get_status_display(self):
        """Возвращает название статуса для отображения на странице."""
        return dict(self.STATUS_CHOICES).get(self.status, "Sale")

    def __str__(self):
        return self.title

    def get_discount_price(self):
        disc_price = float(self.price) - float(self.price) * self.discount / 100
        return disc_price

    def get_first_photo(self):
        if self.images.exists():
            return self.images.first().images.url
        else:
            return 'https://marketplace.canva.com/EAEzBGnWRZY/1/0/900w/' \
                   'canva-white-new-collection-coming-soon-instagram-story-INIOpVla3P8.jpg'


class Color(models.Model):
    title = models.CharField(max_length=255)
    color = ColorField(default='#FF0000')

    def __str__(self):
        return self.title


class Size(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()

    def __str__(self):
        return self.title


class ProductColor(models.Model):
    product = models.ForeignKey(Product, related_name='colors', on_delete=models.CASCADE)
    color = models.ForeignKey(Color, on_delete=models.CASCADE)


    def __str__(self):
        return self.color.color


class ProductSize(models.Model):
    product = models.ForeignKey(Product, related_name='sizes', on_delete=models.CASCADE)
    size = models.ForeignKey(Size, on_delete=models.CASCADE)

    def __str__(self):
        return self.size.title

class ProductImage(models.Model):
    product = models.ForeignKey(Product, related_name='images', on_delete=models.CASCADE)
    images = models.ImageField(upload_to='images/', blank=True, null=True)


class BlogPost(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.ImageField(upload_to='blog_images/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    def __str__(self):
        return self.title


    class Meta:
        ordering = ['-created_at']


class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    username = models.CharField(max_length=255)
    email = models.EmailField()
    review = models.TextField()
    rating = models.IntegerField()
    image = models.ImageField(blank=True, null=True, upload_to='reviews')
    date = models.DateField(auto_now_add=True)


class ContactUs(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=255)
    subject = models.CharField(max_length=255)
    message = models.TextField(max_length=255)
    date = models.DateTimeField(auto_now_add=True)


class WishList(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='wishlist')
    user = models.ForeignKey(User, on_delete=models.CASCADE)


class Comment(models.Model):
    post = models.ForeignKey(BlogPost, related_name='comments', on_delete=models.CASCADE)
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)  # For authenticated users
    name = models.CharField(max_length=255, null=True, blank=True)  # Name for anonymous users
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    parent = models.ForeignKey('self', null=True, blank=True, related_name='replies', on_delete=models.CASCADE)

    def __str__(self):
        return f'Comment by {self.user.username if self.user else self.name} on {self.post}'



class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def get_cart_total_quantity(self):
        # Exclude sold products from the cart total quantity
        cart_products = self.cartproduct_set.exclude(product__status='sold')
        total_quantity = sum([product.quantity for product in cart_products])
        return total_quantity

    @property
    def get_cart_total_price(self):
        # Exclude sold products from the cart total price
        cart_products = self.cartproduct_set.exclude(product__status='sold')
        total_price = sum([product.get_total_price for product in cart_products])
        return total_price



class CartProduct(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE)
    color = models.CharField(default='No', max_length=255, blank=True, null=True)
    size = models.CharField(default='No', max_length=255, null=True, blank=True)
    added_at = models.DateTimeField(auto_now_add=True)
    quantity = models.IntegerField(default=0)

    @property
    def get_total_price(self):
        total_price = (float(self.product.price) - float(self.product.price) * self.product.discount / 100) * self.quantity
        return total_price


class ShippingAddress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE,  null=True)
    country = models.CharField(max_length=255)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=255)
    state = models.CharField(max_length=255)
    zipcode = models.CharField(max_length=255)
    phone = models.CharField(max_length=255)


class Subscriber(models.Model):
    email = models.EmailField(unique=True)
    date_subscribed = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email


class Faqs(models.Model):
    name = models.CharField(max_length=255, default="Default Name")
    email = models.EmailField()
    phone = models.CharField(max_length=255, default="Default Phone")
    subject = models.CharField(max_length=255, default="Default Subject")
    message = models.TextField(max_length=255, default="No message")
    created_at = models.DateTimeField(auto_now_add=True)