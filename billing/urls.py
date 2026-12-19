"""
URL patterns for billing app
"""
from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('', views.dashboard, name='dashboard'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # Customers
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/add/', views.customer_add, name='customer_add'),
    path('customers/<int:pk>/', views.customer_detail, name='customer_detail'),
    path('customers/<int:pk>/edit/', views.customer_edit, name='customer_edit'),
    path('customers/<int:pk>/delete/', views.customer_delete, name='customer_delete'),

    # Products
    path('products/', views.product_list, name='product_list'),
    path('products/add/', views.product_add, name='product_add'),
    path('products/<int:pk>/edit/', views.product_edit, name='product_edit'),
    path('products/<int:pk>/delete/', views.product_delete, name='product_delete'),
    path('api/product/<int:pk>/price/', views.product_price_api, name='product_price_api'),

    # Bills
    path('bills/', views.bill_list, name='bill_list'),
    path('bills/create/', views.bill_create, name='bill_create'),
    path('bills/<int:pk>/', views.bill_detail, name='bill_detail'),
    path('bills/<int:pk>/delete/', views.bill_delete, name='bill_delete'),

    # Payments
    path('bills/<int:bill_pk>/payment/', views.payment_add, name='payment_add'),
    path('payments/', views.payment_list, name='payment_list'),

    # Reports
    path('reports/', views.reports_home, name='reports_home'),
    path('reports/daily/', views.report_daily, name='report_daily'),
    path('reports/monthly/', views.report_monthly, name='report_monthly'),
    path('reports/customer/', views.report_customer, name='report_customer'),
    path('reports/product/', views.report_product, name='report_product'),
    path('reports/revenue/', views.report_revenue, name='report_revenue'),
]
