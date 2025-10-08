from django import forms
from .models import Product
from django.utils.html import strip_tags

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name','price','description','thumbnail','category','is_featured','stock','color','size']

    def clean_name(self):
        return strip_tags(self.cleaned_data.get('name','')).strip()

    def clean_description(self):
        return strip_tags(self.cleaned_data.get('description','')).strip()
