from django import forms
from .models import *
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm


class AddToCartForm(forms.Form):
    size = forms.ModelChoiceField(
        required=False,
        queryset=ProductSize.objects.none(),
        widget=forms.HiddenInput()
    )
    color = forms.ModelChoiceField(
        required=False,
        queryset=ProductColor.objects.none(),
        widget=forms.HiddenInput()
    )
    quantity = forms.IntegerField(
        widget=forms.TextInput(
            attrs={
                'type': 'text',
                'id': 'quantity',
                'name': 'quantity',
                'class': 'form-control input-number text-center p-2 mx-1',
                'value': '1',
            }
        )
    )

    def __init__(self, product, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['size'].queryset = ProductSize.objects.filter(product=product)
        self.fields['color'].queryset = ProductColor.objects.filter(product=product)
        self.fields['quantity'].widget.attrs['data-stock'] = product.in_stock


class RegisterForm(UserCreationForm):
    username = forms.CharField(label='Username', widget=forms.TextInput(attrs={
        'class': 'form-control mb-3 p-4',
        'placeholder': 'Username'
    }))
    full_name = forms.CharField(label='Your full name', widget=forms.TextInput(attrs={
        'class': 'form-control mb-3 p-4',
        'placeholder': 'Your full name'
    }))
    email = forms.EmailField(label='Your email address', widget=forms.EmailInput(attrs={
        'class': 'form-control mb-3 p-4',
        'placeholder': 'Your email address'
    }))
    password1 = forms.CharField(label='Set your password', widget=forms.PasswordInput(attrs={
        'class': 'form-control mb-3 p-4',
        'placeholder': 'Set your password'
    }))
    password2 = forms.CharField(label='Retype your password', widget=forms.PasswordInput(attrs={
        'class': 'form-control mb-3 p-4',
        'placeholder': 'Retype your password'
    }))

    class Meta:
        model = User
        fields = ['username', 'full_name', 'email', 'password1', 'password2']



class LoginForm(AuthenticationForm):
    username = forms.CharField(label='Логин', widget=forms.TextInput(attrs={
        'class': 'form-control mb-3 p-4',
        'placeholder': 'Enter your username'
    }))
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput(attrs={
        'class': 'form-control mb-3 p-4',
        'placeholder': 'Enter password'
    }))


class Meta:
    model = User
    fields = ['email', 'password']


class ReviewForAuthenticated(forms.ModelForm):
    image = forms.ImageField(required=False, widget=forms.FileInput(attrs={
        'class': 'form-control'
    }))
    rating = forms.ChoiceField(
        choices=[(1, ''), (2, ''), (3, ''), (4, ''), (5, '')],
        widget=forms.RadioSelect(attrs={
            'class': 'star-rating'
        })
    )
    review = forms.Field(widget=forms.Textarea(attrs={
        'class': 'form-control'
    }))

    class Meta:
        model = Review
        fields = ['image', 'rating', 'review']


class ReviewForAnonymous(forms.ModelForm):
    image = forms.ImageField(required=False, widget=forms.FileInput(attrs={
        'class': 'form-control'
    }))
    rating = forms.ChoiceField(
        choices=[(1, ''), (2, ''), (3, ''), (4, ''), (5, '')],
        widget=forms.RadioSelect(attrs={
            'class': 'star-rating'
        })
    )
    review = forms.Field(widget=forms.Textarea(attrs={
        'class': 'form-control'
    }))
    username = forms.Field(widget=forms.TextInput(attrs={
        'class': 'form-control'
    }))
    email = forms.EmailField(widget=forms.EmailInput(attrs={
        'class': 'form-control'
    }))

    class Meta:
        model = Review
        fields = ['image', 'rating', 'review', 'username', 'email']


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactUs
        fields = '__all__'
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control shadow-none px-3 py-2',
                'placeholder': 'Write Your Name Here'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control shadow-none px-3 py-2',
                'placeholder': 'Write Your Email Here'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control shadow-none px-3 py-2',
                'placeholder': 'Write Your Phone Here'
            }),
            'subject': forms.TextInput(attrs={
                'class': 'form-control shadow-none px-3 py-2',
                'placeholder': 'Write Your Subject Here'
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control shadow-none px-3 py-2',
                'placeholder': 'Write Your Message Here',
                'style': 'height:150px; text-align:left; vertical-align:top;'
            })
        }


class SubscribeForm(forms.ModelForm):
    class Meta:
        model = Subscriber
        fields = ['email']
        widgets = {
            'email': forms.EmailInput(attrs={
                'class': 'form-control rounded-0 border-black',
                'placeholder': 'Write your email address here...',
            }),
        }


class ShippingAddressForm(forms.ModelForm):
    class Meta:
        model = ShippingAddress
        fields = ['country', 'address', 'city', 'state', 'zipcode', 'phone']
        widgets = {
            'country': forms.TextInput(attrs={
                'class': 'form-control mt-2 mb-4',
                'placeholder': 'Country / Region *'
            }),
            'address': forms.TextInput(attrs={
                'class': 'form-control mt-2 mb-4',
                'placeholder': 'Street Address *'
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-control mt-2 mb-4',
                'placeholder': 'Town / City *'
            }),
            'state': forms.TextInput(attrs={
                'class': 'form-control mt-2 mb-4',
                'placeholder': 'State *'
            }),
            'zipcode': forms.TextInput(attrs={
                'class': 'form-control mt-2 mb-4',
                'placeholder': 'Zipcode *'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control mt-2 mb-4',
                'placeholder': 'Phone *'
            }),

        }


class FaqsForm(forms.ModelForm):
    class Meta:
        model = Faqs
        fields = ['name', 'email', 'phone', 'subject', 'message']  # Все необходимые поля
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control shadow-none px-3 py-2',
                'placeholder': 'Write Your Name Here'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control shadow-none px-3 py-2',
                'placeholder': 'Write Your Email Here'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control shadow-none px-3 py-2',
                'placeholder': 'Write Your Phone Here'
            }),
            'subject': forms.TextInput(attrs={
                'class': 'form-control shadow-none px-3 py-2',
                'placeholder': 'Write Your Subject Here'
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control shadow-none px-3 py-2',
                'placeholder': 'Write Your Message Here',
                'style': 'height:150px; text-align:left; vertical-align:top;'
            })
        }


class CommentForm(forms.ModelForm):
    name = forms.CharField(max_length=255, required=False)  # Only for non-authenticated users
    email = forms.EmailField(required=False)  # Only for non-authenticated users

    class Meta:
        model = Comment
        fields = ['text', 'name', 'email']  # Adjust according to your Comment model
