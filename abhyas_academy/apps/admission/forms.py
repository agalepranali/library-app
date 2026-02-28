"""
Forms for Admission module
"""

from django import forms
from apps.academics.models import Course
from .models import Admission


class AdmissionForm(forms.ModelForm):
    """
    Student admission form
    """
    password_confirmation = forms.CharField(
        widget=forms.PasswordInput(),
        required=False,
        label="Confirm Password"
    )
    
    trial_period = forms.BooleanField(
        required=False,
        label="I want to try the 2-day free trial first"
    )
    
    class Meta:
        model = Admission
        fields = [
            'date_of_birth', 'gender', 'contact_number', 'email_address',
            'permanent_address', 'current_address', 'city', 'state', 'pincode',
            'previous_school', 'previous_board', 'previous_grade_percentage',
            'special_requirements', 'parent_name', 'parent_contact', 'parent_email'
        ]
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'gender': forms.RadioSelect(choices=[('M', 'Male'), ('F', 'Female'), ('O', 'Other')]),
            'contact_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 9876543210'}),
            'email_address': forms.EmailInput(attrs={'class': 'form-control'}),
            'permanent_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'current_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'state': forms.TextInput(attrs={'class': 'form-control'}),
            'pincode': forms.TextInput(attrs={'class': 'form-control'}),
            'previous_school': forms.TextInput(attrs={'class': 'form-control'}),
            'previous_board': forms.TextInput(attrs={'class': 'form-control'}),
            'previous_grade_percentage': forms.NumberInput(attrs={'class': 'form-control'}),
            'special_requirements': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'parent_name': forms.TextInput(attrs={'class': 'form-control'}),
            'parent_contact': forms.TextInput(attrs={'class': 'form-control'}),
            'parent_email': forms.EmailInput(attrs={'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if field.required:
                field.label = field.label + ' *'


class DocumentUploadForm(forms.Form):
    """
    Document upload form for admission
    """
    document_type = forms.ChoiceField(
        choices=[
            ('birth_certificate', 'Birth Certificate'),
            ('previous_marksheet', 'Previous Marksheet'),
            ('transfer_certificate', 'Transfer Certificate'),
            ('identity_proof', 'Identity Proof'),
            ('address_proof', 'Address Proof'),
            ('photograph', 'Photograph'),
        ],
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    document_file = forms.FileField(
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        help_text="PDF, JPG, or PNG (Max 5MB)"
    )
