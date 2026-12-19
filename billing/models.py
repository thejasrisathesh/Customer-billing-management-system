"""
Models for Customer Billing Management System
"""
from django.db import models
from django.utils import timezone


class Customer(models.Model):
    """Customer master table"""
    customer_name = models.CharField(max_length=100, verbose_name="Customer Name")
    phone = models.CharField(max_length=15, unique=True, verbose_name="Phone Number")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['customer_name']
        verbose_name = "Customer"
        verbose_name_plural = "Customers"

    def __str__(self):
        return f"{self.customer_name} ({self.phone})"


class Product(models.Model):
    """Product / Inventory table"""
    product_name = models.CharField(max_length=100, verbose_name="Product Name")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Price (₹)")
    stock = models.IntegerField(default=0, verbose_name="Stock Quantity")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['product_name']
        verbose_name = "Product"
        verbose_name_plural = "Products"

    def __str__(self):
        return f"{self.product_name} (₹{self.price})"

    @property
    def is_low_stock(self):
        return self.stock <= 5


class Bill(models.Model):
    """Bill / Invoice master"""
    invoice_number = models.CharField(max_length=20, unique=True, blank=True, verbose_name="Invoice No.")
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='bills')
    bill_date = models.DateTimeField(default=timezone.now, verbose_name="Bill Date")
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Total Amount (₹)")

    class Meta:
        ordering = ['-bill_date']
        verbose_name = "Bill"
        verbose_name_plural = "Bills"

    def __str__(self):
        return f"Invoice #{self.invoice_number}"

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            # Auto-generate invoice number: INV-YYYYMMDD-XXXX
            date_str = timezone.now().strftime('%Y%m%d')
            last = Bill.objects.filter(invoice_number__startswith=f'INV-{date_str}').count()
            self.invoice_number = f'INV-{date_str}-{str(last + 1).zfill(4)}'
        super().save(*args, **kwargs)

    @property
    def payment_status(self):
        paid = sum(p.amount for p in self.payments.all())
        if paid >= self.total_amount:
            return 'Paid'
        elif paid > 0:
            return 'Partial'
        return 'Unpaid'

    @property
    def amount_paid(self):
        return sum(p.amount for p in self.payments.all())

    @property
    def amount_due(self):
        return self.total_amount - self.amount_paid


class BillItem(models.Model):
    """Line items for a bill"""
    bill = models.ForeignKey(Bill, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Unit Price (₹)")

    class Meta:
        verbose_name = "Bill Item"
        verbose_name_plural = "Bill Items"

    def __str__(self):
        return f"{self.product.product_name} x {self.quantity}"

    @property
    def line_total(self):
        return self.quantity * self.price


class Payment(models.Model):
    """Payment records"""
    PAYMENT_METHODS = [
        ('Cash', 'Cash'),
        ('UPI', 'UPI'),
        ('Card', 'Card / Debit Card'),
        ('Net Banking', 'Net Banking'),
    ]

    bill = models.ForeignKey(Bill, on_delete=models.CASCADE, related_name='payments')
    payment_date = models.DateTimeField(default=timezone.now, verbose_name="Payment Date")
    amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Amount (₹)")
    payment_method = models.CharField(max_length=50, choices=PAYMENT_METHODS, verbose_name="Payment Method")

    class Meta:
        ordering = ['-payment_date']
        verbose_name = "Payment"
        verbose_name_plural = "Payments"

    def __str__(self):
        return f"₹{self.amount} via {self.payment_method} for {self.bill}"
