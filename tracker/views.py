
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
from .forms import UserRegistrationForm, IncomeForm, ExpenseForm, EMIForm, BudgetForm
from .models import Income, Expense, Budget, EMI
from django.http import HttpResponse
from django.db.models import Sum
import bson  
import matplotlib
matplotlib.use('Agg')  
import matplotlib.pyplot as plt

import io
import urllib, base64

# User Registration
def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()

            # Send welcome email after successful registration
            send_mail(
                'Welcome to Your Budget Tracker',
                f'Hi {user.username},\n\nThank you for registering! Start tracking your finances easily.',
                settings.EMAIL_HOST_USER,
                [user.email],
                fail_silently=True,
            )

            return redirect('login')
        else:
            return render(request, 'register.html', {'form': form})
    else:
        form = UserRegistrationForm()
    return render(request, 'register.html', {'form': form})



# User login
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)  # This logs the user in
            return redirect('dashboard')
        else:
            error = 'Invalid username or password'
            return render(request, 'login.html', {'error': error})
    return render(request, 'login.html')


# User logout
def user_logout(request):
    logout(request)
    return redirect('register')


# Dashboard summary
@login_required
def dashboard(request):
    user = request.user
    incomes = Income.objects.filter(user=user)
    expenses = Expense.objects.filter(user=user)

    total_income_value = incomes.aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense_value = expenses.aggregate(Sum('amount'))['amount__sum'] or 0

    # Convert total income and expense if Decimal128 (unlikely here but safe)
    if isinstance(total_income_value, bson.Decimal128):
        total_income = float(total_income_value.to_decimal())
    else:
        total_income = float(total_income_value)

    if isinstance(total_expense_value, bson.Decimal128):
        total_expense = float(total_expense_value.to_decimal())
    else:
        total_expense = float(total_expense_value)

    balance = total_income - total_expense

    budgets = Budget.objects.filter(user=user)
    budget_data = []
    alerts = []

    for budget in budgets:
        spent_value = expenses.filter(category=budget.category).aggregate(Sum('amount'))['amount__sum'] or 0
        if isinstance(spent_value, bson.Decimal128):
            spent = float(spent_value.to_decimal())
        else:
            spent = float(spent_value)

        budget_data.append({'category': budget.category, 'limit': budget.limit_amount, 'spent': spent})

        if spent > budget.limit_amount:
            alerts.append(f'Alert: You have exceeded your budget for {budget.category}')
            # Send alert email if over budget
            send_mail(
                'Budget Limit Exceeded',
                f'Hi {user.username},\n\nYou have exceeded your budget limit for {budget.category}. Please review your expenses.',
                settings.EMAIL_HOST_USER,
                [user.email],
                fail_silently=True,
            )

    context = {
        'total_income': total_income,
        'total_expense': total_expense,
        'balance': balance,
        'budget_data': budget_data,
        'alerts': alerts,
    }
    return render(request, 'dashboard.html', context)


# Add income
@login_required
def add_income(request):
    if request.method == 'POST':
        form = IncomeForm(request.POST)
        if form.is_valid():
            income = form.save(commit=False)
            income.user = request.user
            income.save()
            return redirect('dashboard')
    else:
        form = IncomeForm()
    return render(request, 'add_income.html', {'form': form})


# Add expense
@login_required
def add_expense(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.user = request.user
            expense.save()
            # Check budget and send email if over budget
            budget = Budget.objects.filter(user=request.user, category=expense.category).first()
            if budget and expense.amount > budget.limit_amount:
                send_mail(
                    'Expense Over Budget Alert',
                    f'Hi {request.user.username},\n\nYour expense of {expense.amount} exceeds the budget limit of {budget.limit_amount} for category {expense.category}.',
                    settings.EMAIL_HOST_USER,
                    [request.user.email],
                    fail_silently=True,
                )
            return redirect('dashboard')
    else:
        form = ExpenseForm()
    return render(request, 'add_expense.html', {'form': form})


# Add EMI
@login_required
def add_emi(request):
    if request.method == 'POST':
        form = EMIForm(request.POST)
        if form.is_valid():
            emi = form.save(commit=False)
            emi.user = request.user
            emi.save()
            return redirect('dashboard')
    else:
        form = EMIForm()
    return render(request, 'add_emi.html', {'form': form})


# Set budget
@login_required
def set_budget(request):
    if request.method == 'POST':
        form = BudgetForm(request.POST)
        if form.is_valid():
            budget = form.save(commit=False)
            budget.user = request.user
            budget.save()
            return redirect('dashboard')
    else:
        form = BudgetForm()
    return render(request, 'set_budget.html', {'form': form})


# Report generation (CSV)
@login_required
def generate_report(request):
    import csv

    user = request.user

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="financial_report.csv"'

    writer = csv.writer(response)
    writer.writerow(['Type', 'Category', 'Amount', 'Date'])

    incomes = Income.objects.filter(user=user)
    expenses = Expense.objects.filter(user=user)

    for income in incomes:
        writer.writerow(['Income', income.category, income.amount, income.date])
    for expense in expenses:
        writer.writerow(['Expense', expense.category, expense.amount, expense.date])

    return response

@login_required
def charts_page(request):
    user = request.user

    def generate_bar_chart(labels, totals, title, color):
        plt.figure(figsize=(8, 4))
        plt.bar(labels, totals, color=color)
        plt.title(title)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        buf.seek(0)
        encoded = base64.b64encode(buf.read())
        plt.close()
        return 'data:image/png;base64,' + urllib.parse.quote(encoded.decode())

    income_data = Income.objects.filter(user=user).values('category').annotate(total=Sum('amount')).order_by('-total')
    income_labels = [item['category'] for item in income_data]
    income_totals = [float(item['total']) for item in income_data]
    income_chart_uri = generate_bar_chart(income_labels, income_totals, "Income by Category", "purple")

    expense_data = Expense.objects.filter(user=user).values('category').annotate(total=Sum('amount')).order_by('-total')
    expense_labels = [item['category'] for item in expense_data]
    expense_totals = [float(item['total']) for item in expense_data]
    expense_chart_uri = generate_bar_chart(expense_labels, expense_totals, "Expense by Category", "red")

    emi_data = EMI.objects.filter(user=user).values('description').annotate(total=Sum('amount')).order_by('-total')
    emi_labels = [item['description'] or 'No Description' for item in emi_data]
    emi_totals = [float(item['total']) for item in emi_data]
    emi_chart_uri = generate_bar_chart(emi_labels, emi_totals, "EMI Amounts", "green")

    context = {
        'income_chart_uri': income_chart_uri,
        'expense_chart_uri': expense_chart_uri,
        'emi_chart_uri': emi_chart_uri
    }

    return render(request, 'charts.html', context)
