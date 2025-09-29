import account as account
from django.urls import path

from . import views
from .views import *


urlpatterns = [
    path('', index, name='index'),
    path('shop/', shop, name='shop'),
    path('products/<slug:slug>/', single_product, name='product'),
    path('login/', login_view, name='login'),
    path('register/', register_view, name='register'),
    path('logout/', logout_view, name='logout'),
    path('account/', account, name='account'),
    path('about/', about_view, name='about'),
    path('blog/', blog_view, name='blog'),
    path('blog/<int:pk>/', blog_post_view, name='post'),
    path('blog/<int:pk>/', blog_post_view, name='blog_post'),
    path('blog/<int:pk>/comment/', post_comment, name='post_comment'),
    path('blog/<int:pk>/', views.blog_post_view, name='blog_post'),
    path('save_review/<int:pk>/', save_review, name='save_review'),
    path('contact/', ContactView.as_view(), name='contact'),
    path('wishlist_action/<int:pk>/', wishlist_action, name='wishlist_action'),
    path('wishlist/', wishlist_view, name='wishlist'),
    path('articles/', views.articles_view, name='articles'),

    path('to_cart/<int:product_id>', to_cart, name='to_cart'),

    path('plus_minus/<int:pk>/<str:action>/<str:color>/<str:size>/<int:quantity>', plus_minus, name='plus_minus'),

    path('clear/', clear, name='clear'),
    path('cart/', cart, name='cart'),
    path('subscribe/', subscribe_view, name='subscribe'),
    path('checkout/', checkout, name='checkout'),
    path('process_checkout/', process_checkout, name='process_checkout'),
    path('payment-success/', success_payment, name='success'),
    path('faqs/', FaqsView.as_view(), name='faqs'),
    path('product/<int:pk>/review/', save_review, name='save_review'),


]


