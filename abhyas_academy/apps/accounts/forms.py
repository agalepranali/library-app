"""
Forms for Authentication & Accounts
"""

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm, UserChangeForm

User = get_user_model()


class CustomUserCreationForm(UserCreationForm):
    """
    Custom user creation form
    """
    email = forms.EmailField(required=True)
    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)
    phone = forms.CharField(required=False)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'phone', 'password1', 'password2')
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email


class CustomUserChangeForm(UserChangeForm):
    """
    Custom user update form
    """
    class Meta:
        model = User
        fields = ('email', 'first_name', 'last_name', 'phone', 'date_of_birth', 'profile_picture', 'address', 'city', 'state', 'pincode')


class LoginForm(forms.Form):
    """
    Custom login form
    """
    username_or_email = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username or Email',
            'required': True
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password',
            'required': True
        })
    )
    remember_me = forms.BooleanField(required=False, initial=False)
