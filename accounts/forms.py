from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.exceptions import ValidationError
from .models import CustomUser, Department, Programme

class LoginForm(forms.Form):
    """Custom login form using email"""
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Email address',
            'autofocus': True
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password'
        })
    )
    
    error_messages = {
        'invalid_login': "Invalid email or password.",
        'inactive': "This account is inactive.",
    }

# class RegistrationForm(UserCreationForm):
#     """Custom registration form"""
#     email = forms.EmailField(
#         required=True,
#         widget=forms.EmailInput(attrs={'class': 'form-control'})
#     )
#     first_name = forms.CharField(
#         required=True,
#         widget=forms.TextInput(attrs={'class': 'form-control'})
#     )
#     last_name = forms.CharField(
#         required=True,
#         widget=forms.TextInput(attrs={'class': 'form-control'})
#     )
#     phone = forms.CharField(
#         required=True,
#         widget=forms.TextInput(attrs={'class': 'form-control'})
#     )
    
#     class Meta:
#         model = CustomUser
#         fields = ('email', 'first_name', 'last_name', 'phone', 'password1', 'password2')
    
#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         for field in self.fields:
#             self.fields[field].widget.attrs.update({'class': 'form-control'})
    
#     def clean_email(self):
#         email = self.cleaned_data.get('email')
#         if CustomUser.objects.filter(email=email).exists():
#             raise ValidationError("This email is already in use.")
#         return email

# class StudentProfileForm(forms.ModelForm):
#     """Form for students to complete their profile"""
#     department = forms.ModelChoiceField(
#         queryset=Department.objects.all(),
#         widget=forms.Select(attrs={'class': 'form-select'})
#     )
#     programme = forms.ModelChoiceField(
#         queryset=Programme.objects.none(),
#         widget=forms.Select(attrs={'class': 'form-select'}),
#         required=False
#     )
    
#     class Meta:
#         model = CustomUser
#         fields = ('student_id', 'department', 'programme', 'graduation_year')
#         widgets = {
#             'student_id': forms.TextInput(attrs={'class': 'form-control'}),
#             'graduation_year': forms.NumberInput(attrs={'class': 'form-control'}),
#         }
    
#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
        
#         if 'department' in self.data:
#             try:
#                 department_id = int(self.data.get('department'))
#                 self.fields['programme'].queryset = Programme.objects.filter(department_id=department_id)
#             except (ValueError, TypeError):
#                 pass
#         elif self.instance.pk and self.instance.department:
#             self.fields['programme'].queryset = self.instance.department.programme_set.all()