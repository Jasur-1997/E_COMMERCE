from django.contrib import messages
from django.contrib.auth import login, logout
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.views.decorators.http import require_POST

from .models import *
from django.core.paginator import Paginator
from django.db.models import ExpressionWrapper, F, FloatField
from .forms import AddToCartForm, LoginForm, RegisterForm, ReviewForAuthenticated, ContactForm, ReviewForAnonymous, \
    SubscribeForm, ShippingAddress, ShippingAddressForm, FaqsForm
from django.views.generic import CreateView
from .utils import CartForAnonymousUser, CartForAuthenticateUser
import os
import stripe
from random import choice, sample


# Create your views here.

def blog_view(request):
    posts = BlogPost.objects.all().order_by('-created_at')  # Fetch all blog posts
    recent_posts = BlogPost.objects.all().order_by('-created_at')[:3]  # Fetch recent posts
    paginator = Paginator(posts, 3)  # Paginate the results

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'posts': page_obj,  # Pass the paginated posts
        'title': 'Blog',
        'recent_posts': recent_posts,
    }

    return render(request, 'clothes/blog.html', context)

def index(request):
    tags = Tag.objects.all()
    posts = BlogPost.objects.all().order_by('-created_at')[:3]
    context = {
        'tags': tags,
        'posts': posts,
        'title': 'Homepage'
    }

    return render(request, 'clothes/index.html', context)


def blog_post_view(request, pk):

    post = get_object_or_404(BlogPost, pk=pk)

    products = Product.objects.all()
    random_products = sample(list(products), 4) if products.count() >= 4 else products
    previous_post = BlogPost.objects.filter(pk__lt=post.pk).order_by('-pk').first()
    next_post = BlogPost.objects.filter(pk__gt=post.pk).order_by('pk').first()
    comments = post.comments.all()

    context = {
        'post': post,
        'title': post.title,
        'products': random_products,
        'previous_post': previous_post,
        'next_post': next_post,
        'comments': comments
    }
    posts = BlogPost.objects.all()
    data = []
    while len(data) < 4:
        random_article = choice(posts)
        if random_article not in data and random_article != posts:
            data.append(random_article)
        context['posts'] = posts
    return render(request, 'clothes/single-post.html', context)


def news_articles_view(request):
    posts = BlogPost.objects.all()
    context = {
        'posts': posts
    }
    print(posts)
    return render(request, 'clothes/components/_articles.html', context)

def articles_view(request):
    posts = BlogPost.objects.all()
    data = []
    context = {
        'posts': posts,
        'title': 'Articles'

    }
    while len(data) < 2:
        random_article = choice(posts)
        if random_article not in data and random_article != posts:
            data.append(random_article)
    return render(request, 'clothes/_articles.html', context)


def about_view(request):
    context = {
        'title': 'About'
    }
    return render(request, 'clothes/about-us.html', context)





def faqs(request):

    context = {

        'title': 'FAQs'
    }

    return render(request, 'clothes/faqs.html', context)



class ProductFilter:
    def __init__(self, request, queryset):
        self.request = request
        self.queryset = queryset

    def filter_by_category(self):
        category = self.request.GET.get('category')
        if category:
            self.queryset = self.queryset.filter(category__id=category)
        return self

    def filter_by_brand(self):
        brand = self.request.GET.get('brand')
        if brand:
            self.queryset = self.queryset.filter(brand__id=brand)
        return self

    def filter_by_tag(self):
        tag = self.request.GET.get('tag')
        if tag:
            self.queryset = self.queryset.filter(tags__id=tag)
        return self

    def filter_by_price(self):
        price = self.request.GET.get('price')
        self.queryset = self.queryset.annotate(
            discount_price=ExpressionWrapper(
                F('price') - F('price') * F('discount') / 100.0,
                output_field=FloatField()
            )
        )
        if price:
            if price == '0_100':
                self.queryset = self.queryset.filter(discount_price__lt=100)
            elif price == '100_250':
                self.queryset = self.queryset.filter(discount_price__gte=100, discount_price__lt=250)
            elif price == '250_500':
                self.queryset = self.queryset.filter(discount_price__gte=250, discount_price__lt=500)
            elif price == '500_1000':
                self.queryset = self.queryset.filter(discount_price__gte=500, discount_price__lt=1000)
            elif price == '1000_5000':
                self.queryset = self.queryset.filter(discount_price__gte=1000, discount_price__lt=5000)
            elif price == 'more_5000':
                self.queryset = self.queryset.filter(discount_price__gt=5000)
        return self

    def sort_by(self):
        sort = self.request.GET.get('sort')
        if sort:
            self.queryset = self.queryset.order_by(sort)
        return self

    def paginate(self):
        page = self.request.GET.get('page', 1)
        paginator = Paginator(self.queryset, 9)
        return paginator.get_page(page)

    def get_queryset(self):
        return self.filter_by_category().filter_by_brand().filter_by_tag().filter_by_price().sort_by().queryset



def shop(request):
    products = Product.objects.all()


    products = products.order_by('id')

    products_filter = ProductFilter(request, products)
    products = (products_filter
                .filter_by_category()
                .filter_by_brand()
                .filter_by_tag()
                .filter_by_price()
                .sort_by()
                .get_queryset())

    paginated_products = products_filter.paginate()
    context = {
        'products': paginated_products,
        'title': 'All products'
    }
    return render(request, 'clothes/shop.html', context)


def single_product(request, slug):
    try:
        product = Product.objects.get(slug=slug)
        form = AddToCartForm(product)
        if request.user.is_authenticated:
            review_form = ReviewForAuthenticated()
        else:
            review_form = ReviewForAnonymous()
        reviews = Review.objects.filter(product=product)
        context = {
            'product': product,
            'form': form,
            'review_form': review_form,
            'reviews': reviews,
            'title': product.title
        }
        return render(request, 'clothes/single-product.html', context)
    except Exception as e:
        print(e)
        return render(request, 'clothes/error.html')


def login_view(request):
    if request.method == 'POST':
        login_form = LoginForm(data=request.POST)
        if login_form.is_valid():
            user = login_form.get_user()
            if user:
                login(request, user)
                return redirect('index')
            else:

                return redirect('account')
        else:

            return render(request, 'clothes/account.html', {
                'login_form': login_form,
                'register_form': RegisterForm()
            })


    return render(request, 'clothes/account.html', {
        'login_form': LoginForm(),
        'register_form': RegisterForm(),

    })


def register_view(request):
    if request.method == 'POST':
        register_form = RegisterForm(data=request.POST)
        if register_form.is_valid():
            user = register_form.save()
            return redirect('account')
        else:
            return redirect('account')


def logout_view(request):
    if request.user.is_authenticated:
        # Переносим корзину в сессию при разлогине
        cart = CartForAuthenticateUser(request)
        cart_info = cart.get_cart_info()
        session_cart = request.session.get('cart', {})
        for product in cart_info['products']:
            product_id = product.product.pk
            session_cart[str(product_id)] = {
                'quantity': product.quantity,
                'size': product.size,
                'color': product.color
            }
        request.session['cart'] = session_cart
        request.session['product_count'] = sum([item['quantity'] for item in session_cart.values()])
        request.session.modified = True

    logout(request)
    return redirect('index')


def account(request):
    login_form = LoginForm()
    register_form = RegisterForm()
    context = {
        'login_form': login_form,
        'register_form': register_form,
        'title': "Log in or Sign up"
    }
    return render(request, 'clothes/account.html', context)


def save_review(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        if request.user.is_authenticated:
            form = ReviewForAuthenticated(request.POST, request.FILES)
            if form.is_valid():
                review = form.save(commit=False)
                review.product = product
                review.username = request.user.username
                review.email = request.user.email
                review.rating = request.POST.get('rating')
                review.save()
                return redirect('product', product.slug)
        else:
            form = ReviewForAnonymous(request.POST, request.FILES)
            if form.is_valid():
                review = form.save(commit=False)
                review.product = product
                review.rating = request.POST.get('rating')
                review.save()
                return redirect('product', product.slug)

    # Handle the form and redirect as necessary
    return redirect('product', product.slug)


class ContactView(CreateView):
    model = ContactUs
    form_class = ContactForm
    template_name = 'clothes/contact.html'
    success_url = reverse_lazy('contact')
    extra_context = {
        'title': 'Get in touch'
    }

def wishlist_action(request, pk):
    product = Product.objects.get(pk=pk)

    if request.user.is_authenticated:
        # For authenticated users
        user = request.user
        if WishList.objects.filter(user=user, product=product).exists():
            wish = WishList.objects.get(user=user, product=product)
            wish.delete()
        else:
            WishList.objects.create(user=user, product=product)

        # Update wishlist count in session
        wishlist_count = WishList.objects.filter(user=user).count()
        request.session['wishlist_count'] = wishlist_count

    else:
        # For non-authenticated users, use the session
        wishlist = request.session.get('wishlist', [])
        if pk in wishlist:
            wishlist.remove(pk)  # Remove product from wishlist
        else:
            wishlist.append(pk)  # Add product to wishlist

        # Save the updated wishlist to the session
        request.session['wishlist'] = wishlist
        request.session['wishlist_count'] = len(wishlist)

    # Redirect back to the referring page
    return redirect(request.META.get('HTTP_REFERER'))



def wishlist_view(request):
    if request.user.is_authenticated:
        # For authenticated users, fetch from the database
        user = request.user
        wishlist = WishList.objects.filter(user=user)
        products = [i.product for i in wishlist]
    else:
        # For non-authenticated users, fetch from session
        wishlist = request.session.get('wishlist', [])
        products = Product.objects.filter(pk__in=wishlist)  # Fetch products from session wishlist

    context = {
        'products': products,
        'title': 'Wishlist',
    }
    return render(request, 'clothes/wishlist.html', context)


@require_POST
def post_comment(request, pk):
    post = get_object_or_404(BlogPost, pk=pk)
    comment_content = request.POST.get('comment')

    if request.user.is_authenticated:
        # Authenticated user, create comment with user object
        Comment.objects.create(post=post, text=comment_content, user=request.user)
    else:
        # Anonymous user, use the 'name' field from the form
        anonymous_name = request.POST.get('name')
        Comment.objects.create(post=post, text=comment_content, name=anonymous_name)

    return redirect('blog_post', pk=post.pk)



def to_cart(request, product_id):
    product = Product.objects.get(pk=product_id)
    if request.method == 'POST':
        form = AddToCartForm(data=request.POST, product=product)
        if form.is_valid():
            quantity = form.cleaned_data.get('quantity', 1)
            color = form.cleaned_data.get('color', None)
            if color:
                color = color.color.title
            else:
                color = 'No'

            size = form.cleaned_data.get('size', None)
            if size:
                size = size.size.title
            else:
                size = 'No'

            # Добавление товара в корзину для аутентифицированного пользователя
            if request.user.is_authenticated:
                CartForAuthenticateUser(request, product_id, 'add', color, size, quantity)
            else:
                CartForAnonymousUser(request, product_id, 'add', color, size, quantity)

            # Обновление сессии для отображения количества товаров в корзине
            if 'product_count' not in request.session:
                request.session['product_count'] = 0

            # Увеличиваем счетчик товаров в корзине
            request.session['product_count'] += quantity

            # Сохраняем сессию
            request.session.modified = True

    return redirect('product', product.slug)



def plus_minus(request, pk, action, color, size, quantity):
    product = Product.objects.get(pk=pk)

    if request.user.is_authenticated:
        # Работа с корзиной для авторизованных пользователей
        cart = CartForAuthenticateUser(request)
        cart_info = cart.get_cart_info()

        try:
            cart_product = CartProduct.objects.get(cart=cart_info['cart'], product_id=pk, color=color, size=size)
        except CartProduct.DoesNotExist:
            return redirect('cart')

        if action == 'add':
            if product.in_stock >= int(quantity):
                cart_product.quantity += int(quantity)
                product.in_stock -= int(quantity)
                cart_product.save()
                product.save()

        elif action == 'delete':
            if quantity > 0:
                if cart_product.quantity >= int(quantity):
                    cart_product.quantity -= int(quantity)
                    product.in_stock += int(quantity)
                    cart_product.save()
                    product.save()

                if cart_product.quantity <= 0:
                    product.in_stock += cart_product.quantity
                    cart_product.delete()
                    product.save()

            elif quantity == 0:
                product.in_stock += cart_product.quantity
                cart_product.delete()
                product.save()

        # Обновляем количество товаров в сессии
        request.session['product_count'] = cart.get_cart_info()['cart_total_quantity']
        request.session.modified = True

    else:
        # Работа с корзиной для неавторизованных пользователей
        cart = request.session.get('cart', {})

        cart_product = None
        for item_id, item in cart.items():
            if str(pk) == item_id and item['size'] == size and item['color'] == color:
                cart_product = item
                break

        if not cart_product:
            return redirect('cart')

        if action == 'add':
            if product.in_stock >= int(quantity):
                cart_product['quantity'] += int(quantity)
                product.in_stock -= int(quantity)

        elif action == 'delete':
            if cart_product['quantity'] >= int(quantity) and quantity > 0:
                cart_product['quantity'] -= int(quantity)
                product.in_stock += int(quantity)

                if cart_product['quantity'] <= 0:
                    del cart[str(pk)]

            elif quantity == 0:
                product.in_stock += cart_product['quantity']
                del cart[str(pk)]

        # Сохраняем изменения в сессии и обновляем количество товаров в корзине
        request.session['cart'] = cart
        request.session['product_count'] = sum(item['quantity'] for item in cart.values())
        product.save()
        request.session.modified = True

    return redirect('cart')








def cart(request):
    if request.user.is_authenticated:
        cart = CartForAuthenticateUser(request)
    else:
        cart = CartForAnonymousUser(request)
    cart_info = cart.get_cart_info()
    cart_info['title'] = 'My Cart'
    return render(request, 'clothes/cart.html', cart_info)


def clear(request):
    if request.user.is_authenticated:
        cart = CartForAuthenticateUser(request)
    else:
        cart = CartForAnonymousUser(request)
    cart.clear()

    # Reset the session cart count to 0
    request.session['product_count'] = 0
    request.session.modified = True
    return redirect('cart')


def subscribe_view(request):
    if request.method == 'POST':
        form = SubscribeForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'You have successfully subscribed!')
            return redirect('index')
        else:
            messages.error(request, 'There was an error with your submission.')
    else:
        form = SubscribeForm()

    return render(request, 'clothes/account.html', {'form': form})

def checkout(request):
    if request.user.is_authenticated:
        cart = CartForAuthenticateUser(request)
    else:
        cart = CartForAnonymousUser(request)
    cart_info = cart.get_cart_info()
    context = {
        'shipping_form': ShippingAddressForm(),
        'title': 'Checkout',
        'cart_total_quantity': cart_info['cart_total_quantity'],
        'cart_total_price': cart_info['cart_total_price'],
        'order': cart_info['cart'],
        'products': cart_info['products']
    }
    if not request.user.is_authenticated:
        context['register_form'] = RegisterForm()
    return render(request, 'clothes/checkout.html', context)

def sync_cart(request, user):
    session_cart = request.session.get('cart', {})
    if session_cart:
        # Переносим товары из сессионной корзины в корзину пользователя
        for product_id, item in session_cart.items():
            product = Product.objects.get(pk=product_id)
            quantity = item['quantity']
            color = item['color']
            size = item['size']
            CartForAuthenticateUser(request, product.pk, 'add', color, size, quantity)

        # Очищаем сессионную корзину
        del request.session['cart']
        request.session['product_count'] = 0
        request.session.modified = True


def process_checkout(request):
    if request.method == 'POST':
        if not request.user.is_authenticated:
            # Handle registration for new users
            register_form = RegisterForm(data=request.POST)

            if register_form.is_valid():
                user = register_form.save()
                login(request, user)  # Log the user in after successful registration
                sync_cart(request, user)  # Sync the session cart with the user's cart
                # Do not redirect to 'success' here! Continue to create a Stripe session.

            else:
                # If registration form is invalid, re-render the checkout page with errors
                print(register_form.errors)  # Debugging
                messages.error(request, "There was an error with your registration.")

                # Handle the cart for anonymous users
                cart = CartForAnonymousUser(request)
                cart_info = cart.get_cart_info()

                context = {
                    'register_form': register_form,  # Pass the invalid form to the template
                    'shipping_form': ShippingAddressForm(),  # New form for shipping
                    'title': 'Checkout',
                    'cart_total_quantity': cart_info['cart_total_quantity'],
                    'cart_total_price': cart_info['cart_total_price'],
                    'order': cart_info['cart'],
                    'products': cart_info['products'],
                }
                return render(request, 'clothes/checkout.html', context)

        # Handle the shipping address form
        shipping_form = ShippingAddressForm(data=request.POST)
        if shipping_form.is_valid():
            shipping_address = shipping_form.save(commit=False)
            shipping_address.user = request.user if request.user.is_authenticated else None
            shipping_address.save()

            # Handle the authenticated or anonymous user's cart
            cart = CartForAuthenticateUser(request) if request.user.is_authenticated else CartForAnonymousUser(request)
            cart_info = cart.get_cart_info()
            cart_products = cart_info['products']

            # Ensure there are products in the cart
            if not cart_products:
                messages.error(request, "Your cart is empty.")
                return redirect('cart')

            # Create Stripe session for checkout
            try:
                stripe.api_key = 'STRIPE_KEY'

                # Prepare line items for Stripe
                line_items = [{
                    'price_data': {
                        'currency': 'usd',
                        'product_data': {
                            'name': cart_product.product.title,
                            'description': cart_product.product.description
                        },
                        'unit_amount': int(cart_product.product.get_discount_price() * 100),  # Convert price to cents
                    },
                    'quantity': cart_product.quantity
                } for cart_product in cart_products]

                # Create a Stripe checkout session
                session = stripe.checkout.Session.create(
                    line_items=line_items,
                    mode='payment',
                    success_url=request.build_absolute_uri(reverse('success')),
                    cancel_url=request.build_absolute_uri(reverse('checkout')),
                )

                # Redirect to Stripe checkout page
                return redirect(session.url, 303)

            except Exception as e:
                print(f"Stripe Error: {e}")  # Print the error for debugging
                messages.error(request, "There was an error with your payment.")
                return redirect('checkout')

        # If shipping form is invalid
        messages.error(request, "There was an error with your shipping details.")
        return redirect('checkout')

    return redirect('checkout')



def success_payment(request):
    cart = CartForAuthenticateUser(request)
    cart.clear()
    context = {
        'title': 'Success'
    }
    return render(request, 'clothes/thank-you.html', context)


class FaqsView(CreateView):
    model = Faqs
    form_class = FaqsForm
    template_name = 'clothes/faqs.html'
    success_url = reverse_lazy('contact')
    extra_context = {
        'title': 'Faqs'
    }


