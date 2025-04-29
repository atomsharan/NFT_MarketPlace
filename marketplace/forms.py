from django import forms
from .models import NFCToken

class TokenCreateForm(forms.ModelForm):
    class Meta:
        model = NFCToken
        fields = ('name', 'description', 'image', 'price', 'category')

class TokenSearchForm(forms.Form):
    query = forms.CharField(required=False, label='Search')
    category = forms.ChoiceField(
        required=False,
        choices=[('', 'All Categories')] + NFCToken.CATEGORY_CHOICES,
        label='Category'
    )
    min_price = forms.DecimalField(required=False, min_value=0, label='Min Price')
    max_price = forms.DecimalField(required=False, min_value=0, label='Max Price')
