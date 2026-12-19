"""
Admin registrations for Customer Billing Management System
"""
from django.contrib import admin
from .models import Customer, Product, Bill, BillItem, Payment


class BillItemInline(admin.TabularInline):
    model = BillItem
    extra = 1
    readonly_fields = ('line_total',)


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer_name', 'phone', 'created_at')
    search_fields = ('customer_name', 'phone')
    list_per_page = 20


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'product_name', 'price', 'stock', 'is_low_stock')
    search_fields = ('product_name',)
    list_filter = ('stock',)
    list_per_page = 20


@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    list_display = ('invoice_number', 'customer', 'bill_date', 'total_amount', 'payment_status')
    search_fields = ('invoice_number', 'customer__customer_name')
    list_filter = ('bill_date',)
    inlines = [BillItemInline, PaymentInline]
    readonly_fields = ('invoice_number',)
    list_per_page = 20


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'bill', 'amount', 'payment_method', 'payment_date')
    list_filter = ('payment_method', 'payment_date')
    list_per_page = 20
