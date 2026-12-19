"""
Forms for Customer Billing Management System
"""
from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import Customer, Product, Bill, BillItem, Payment


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'})
    )


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['customer_name', 'phone']
        widgets = {
            'customer_name': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Enter customer name'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Enter phone number'
            }),
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if not phone.isdigit():
            raise forms.ValidationError("Phone number must contain only digits.")
        if len(phone) < 10 or len(phone) > 15:
            raise forms.ValidationError("Phone number must be 10–15 digits.")
        # Check uniqueness excluding current instance
        qs = Customer.objects.filter(phone=phone)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("A customer with this phone number already exists.")
        return phone


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['product_name', 'price', 'stock']
        widgets = {
            'product_name': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'Enter product name'
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control', 'min': '0', 'step': '0.01'
            }),
            'stock': forms.NumberInput(attrs={
                'class': 'form-control', 'min': '0'
            }),
        }

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is not None and price < 0:
            raise forms.ValidationError("Price cannot be negative.")
        return price

    def clean_stock(self):
        stock = self.cleaned_data.get('stock')
        if stock is not None and stock < 0:
            raise forms.ValidationError("Stock cannot be negative.")
        return stock


class BillForm(forms.ModelForm):
    class Meta:
        model = Bill
        fields = ['customer']
        widgets = {
            'customer': forms.Select(attrs={'class': 'form-select'}),
        }


class BillItemForm(forms.ModelForm):
    class Meta:
        model = BillItem
        fields = ['product', 'quantity', 'price']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-select product-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control qty-input', 'min': '1'}),
            'price': forms.NumberInput(attrs={
                'class': 'form-control price-input', 'min': '0', 'step': '0.01', 'readonly': 'readonly'
            }),
        }


BillItemFormSet = forms.inlineformset_factory(
    Bill, BillItem,
    form=BillItemForm,
    fields=['product', 'quantity', 'price'],
    extra=1,
    can_delete=True,
    min_num=1,
    validate_min=True,
)


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['amount', 'payment_method']
        widgets = {
            'amount': forms.NumberInput(attrs={
                'class': 'form-control', 'min': '0.01', 'step': '0.01'
            }),
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, bill=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.bill = bill

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount is not None and amount <= 0:
            raise forms.ValidationError("Amount must be greater than zero.")
        if self.bill and amount:
            due = self.bill.amount_due
            if amount > due:
                raise forms.ValidationError(f"Amount exceeds due balance of ₹{due:.2f}.")
        return amount
