"""
Views for Customer Billing Management System
All protected by @login_required. Admin-only operations check request.user.is_staff.
"""
import json
from datetime import date, timedelta
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Sum, Count, Q
from django.db.models.functions import TruncMonth, TruncDate
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import (BillForm, BillItemFormSet, CustomerForm, LoginForm,
                    PaymentForm, ProductForm)
from .models import Bill, BillItem, Customer, Payment, Product


# ─────────────────────────── Auth ────────────────────────────

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        messages.success(request, f"Welcome, {form.get_user().get_full_name() or form.get_user().username}!")
        return redirect(request.GET.get('next', 'dashboard'))
    return render(request, 'billing/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


# ─────────────────────────── Dashboard ────────────────────────

@login_required
def dashboard(request):
    today = date.today()
    total_customers = Customer.objects.count()
    total_products = Product.objects.count()
    total_bills = Bill.objects.count()
    total_revenue = Payment.objects.aggregate(t=Sum('amount'))['t'] or Decimal('0')

    recent_bills = Bill.objects.select_related('customer').order_by('-bill_date')[:10]
    low_stock = Product.objects.filter(stock__lte=5).order_by('stock')[:10]

    # Today's revenue
    today_revenue = Payment.objects.filter(
        payment_date__date=today
    ).aggregate(t=Sum('amount'))['t'] or Decimal('0')

    context = {
        'total_customers': total_customers,
        'total_products': total_products,
        'total_bills': total_bills,
        'total_revenue': total_revenue,
        'today_revenue': today_revenue,
        'recent_bills': recent_bills,
        'low_stock': low_stock,
    }
    return render(request, 'billing/dashboard.html', context)


# ─────────────────────────── Customers ────────────────────────

@login_required
def customer_list(request):
    q = request.GET.get('q', '').strip()
    customers = Customer.objects.all()
    if q:
        customers = customers.filter(
            Q(customer_name__icontains=q) | Q(phone__icontains=q)
        )
    return render(request, 'billing/customer_list.html', {'customers': customers, 'q': q})


@login_required
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    bills = customer.bills.order_by('-bill_date')
    return render(request, 'billing/customer_detail.html', {'customer': customer, 'bills': bills})


@login_required
def customer_add(request):
    form = CustomerForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Customer added successfully.")
        return redirect('customer_list')
    return render(request, 'billing/customer_form.html', {'form': form, 'title': 'Add Customer'})


@login_required
def customer_edit(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    form = CustomerForm(request.POST or None, instance=customer)
    if form.is_valid():
        form.save()
        messages.success(request, "Customer updated successfully.")
        return redirect('customer_list')
    return render(request, 'billing/customer_form.html', {'form': form, 'title': 'Edit Customer', 'customer': customer})


@login_required
def customer_delete(request, pk):
    if not request.user.is_staff:
        messages.error(request, "Only admins can delete customers.")
        return redirect('customer_list')
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == 'POST':
        customer.delete()
        messages.success(request, "Customer deleted.")
        return redirect('customer_list')
    return render(request, 'billing/confirm_delete.html', {'object': customer, 'type': 'Customer'})


# ─────────────────────────── Products ─────────────────────────

@login_required
def product_list(request):
    q = request.GET.get('q', '').strip()
    products = Product.objects.all()
    if q:
        products = products.filter(product_name__icontains=q)
    return render(request, 'billing/product_list.html', {'products': products, 'q': q})


@login_required
def product_add(request):
    form = ProductForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Product added successfully.")
        return redirect('product_list')
    return render(request, 'billing/product_form.html', {'form': form, 'title': 'Add Product'})


@login_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, instance=product)
    if form.is_valid():
        form.save()
        messages.success(request, "Product updated successfully.")
        return redirect('product_list')
    return render(request, 'billing/product_form.html', {'form': form, 'title': 'Edit Product', 'product': product})


@login_required
def product_delete(request, pk):
    if not request.user.is_staff:
        messages.error(request, "Only admins can delete products.")
        return redirect('product_list')
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        product.delete()
        messages.success(request, "Product deleted.")
        return redirect('product_list')
    return render(request, 'billing/confirm_delete.html', {'object': product, 'type': 'Product'})


# API endpoint for product price (used in bill form JS)
@login_required
def product_price_api(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return JsonResponse({'price': str(product.price), 'stock': product.stock})


# ─────────────────────────── Bills ────────────────────────────

@login_required
def bill_list(request):
    q = request.GET.get('q', '').strip()
    bills = Bill.objects.select_related('customer').order_by('-bill_date')
    if q:
        bills = bills.filter(
            Q(invoice_number__icontains=q) | Q(customer__customer_name__icontains=q)
        )
    return render(request, 'billing/bill_list.html', {'bills': bills, 'q': q})


@login_required
def bill_detail(request, pk):
    bill = get_object_or_404(Bill.objects.prefetch_related('items__product', 'payments'), pk=pk)
    payment_form = PaymentForm(bill=bill)
    return render(request, 'billing/bill_detail.html', {'bill': bill, 'payment_form': payment_form})


@login_required
@transaction.atomic
def bill_create(request):
    if request.method == 'POST':
        form = BillForm(request.POST)
        formset = BillItemFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            bill = form.save(commit=False)
            bill.total_amount = Decimal('0')
            bill.save()

            total = Decimal('0')
            for item_form in formset:
                if item_form.cleaned_data and not item_form.cleaned_data.get('DELETE'):
                    item = item_form.save(commit=False)
                    item.bill = bill
                    # Deduct stock
                    product = item.product
                    if item.quantity > product.stock:
                        messages.error(request, f"Insufficient stock for {product.product_name}.")
                        transaction.set_rollback(True)
                        return render(request, 'billing/bill_form.html', {'form': form, 'formset': formset})
                    product.stock -= item.quantity
                    product.save()
                    item.save()
                    total += item.line_total

            bill.total_amount = total
            bill.save()
            messages.success(request, f"Bill {bill.invoice_number} created successfully.")
            return redirect('bill_detail', pk=bill.pk)
    else:
        form = BillForm()
        formset = BillItemFormSet()

    products_json = json.dumps({
        str(p.pk): {'price': str(p.price), 'stock': p.stock, 'name': p.product_name}
        for p in Product.objects.all()
    })
    return render(request, 'billing/bill_form.html', {
        'form': form,
        'formset': formset,
        'products_json': products_json,
    })


@login_required
def bill_delete(request, pk):
    if not request.user.is_staff:
        messages.error(request, "Only admins can delete bills.")
        return redirect('bill_list')
    bill = get_object_or_404(Bill, pk=pk)
    if request.method == 'POST':
        # Restore stock
        for item in bill.items.all():
            item.product.stock += item.quantity
            item.product.save()
        bill.delete()
        messages.success(request, "Bill deleted and stock restored.")
        return redirect('bill_list')
    return render(request, 'billing/confirm_delete.html', {'object': bill, 'type': 'Bill'})


# ─────────────────────────── Payments ─────────────────────────

@login_required
def payment_add(request, bill_pk):
    bill = get_object_or_404(Bill, pk=bill_pk)
    if request.method == 'POST':
        form = PaymentForm(request.POST, bill=bill)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.bill = bill
            payment.save()
            messages.success(request, f"Payment of ₹{payment.amount} recorded via {payment.payment_method}.")
        else:
            for error in form.errors.values():
                messages.error(request, error.as_text())
    return redirect('bill_detail', pk=bill_pk)


@login_required
def payment_list(request):
    payments = Payment.objects.select_related('bill__customer').order_by('-payment_date')
    return render(request, 'billing/payment_list.html', {'payments': payments})


# ─────────────────────────── Reports ──────────────────────────

@login_required
def reports_home(request):
    return render(request, 'billing/reports_home.html')


@login_required
def report_daily(request):
    """Daily sales for the last 30 days"""
    end = date.today()
    start = end - timedelta(days=29)
    daily = (
        Payment.objects
        .filter(payment_date__date__range=[start, end])
        .annotate(day=TruncDate('payment_date'))
        .values('day')
        .annotate(revenue=Sum('amount'), count=Count('id'))
        .order_by('day')
    )
    return render(request, 'billing/report_daily.html', {'data': list(daily), 'start': start, 'end': end})


@login_required
def report_monthly(request):
    """Monthly revenue report"""
    monthly = (
        Payment.objects
        .annotate(month=TruncMonth('payment_date'))
        .values('month')
        .annotate(revenue=Sum('amount'), count=Count('id'))
        .order_by('-month')[:12]
    )
    return render(request, 'billing/report_monthly.html', {'data': list(monthly)})


@login_required
def report_customer(request):
    """Customer-wise revenue"""
    customers = (
        Customer.objects
        .annotate(
            total_bills=Count('bills', distinct=True),
            total_revenue=Sum('bills__payments__amount')
        )
        .order_by('-total_revenue')
    )
    return render(request, 'billing/report_customer.html', {'customers': customers})


@login_required
def report_product(request):
    """Product-wise sales"""
    products = (
        Product.objects
        .annotate(
            total_sold=Sum('billitem__quantity'),
            total_revenue=Sum('billitem__price')
        )
        .order_by('-total_revenue')
    )
    return render(request, 'billing/report_product.html', {'products': products})


@login_required
def report_revenue(request):
    """Total revenue summary"""
    total_revenue = Payment.objects.aggregate(t=Sum('amount'))['t'] or Decimal('0')
    by_method = (
        Payment.objects
        .values('payment_method')
        .annotate(total=Sum('amount'), count=Count('id'))
        .order_by('-total')
    )
    total_bills = Bill.objects.count()
    total_customers = Customer.objects.count()
    avg_bill = (total_revenue / total_bills) if total_bills else Decimal('0')
    return render(request, 'billing/report_revenue.html', {
        'total_revenue': total_revenue,
        'by_method': list(by_method),
        'total_bills': total_bills,
        'total_customers': total_customers,
        'avg_bill': avg_bill,
    })
