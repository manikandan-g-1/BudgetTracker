from django.urls import path
from . import views
from django.shortcuts import redirect

def home_redirect(request):
    if not request.user.is_authenticated:
        return redirect('login')  # or redirect to a landing page
    else:
        return redirect('dashboard')

urlpatterns = [
    path('', home_redirect, name='home_redirect'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('add_income/', views.add_income, name='add_income'),
    path('add_expense/', views.add_expense, name='add_expense'),
    path('add_emi/', views.add_emi, name='add_emi'),
    path('set_budget/', views.set_budget, name='set_budget'),
    path('reports/', views.generate_report, name='reports'),
    path('charts/', views.charts_page, name='charts_page'),

]
