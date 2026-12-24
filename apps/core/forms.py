from django import forms
from .models import ContactMessage


class ContactForm(forms.ModelForm):
    website = forms.CharField(required=False)  # honeypot: people never see it

    class Meta:
        model = ContactMessage
        fields = ['name', 'phone', 'email', 'message']
        widgets = {'message': forms.Textarea(attrs={'rows': 5})}

    def clean_website(self):
        if self.cleaned_data['website']:
            raise forms.ValidationError('Spam detected.')
        return ''
