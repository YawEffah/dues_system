from django import forms
from .models import Due

class PaymentForm(forms.Form):
    due = forms.ModelChoiceField(queryset=Due.objects.none())
    
    def __init__(self, *args, **kwargs):
        dues = kwargs.pop('dues', None)
        super().__init__(*args, **kwargs)
        
        if dues is not None:
            self.fields['due'].queryset = dues
        
        self.fields['due'].widget.attrs.update({
            'class': 'form-select',
            'required': 'required'
        })
    
    def clean_due(self):
        due = self.cleaned_data['due']
        if not due.is_active:
            raise forms.ValidationError("This due is no longer active")
        return due