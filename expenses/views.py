from django.shortcuts import render, redirect
from django.shortcuts import get_object_or_404
from django.db.models import Sum
from .models import Expense
from datetime import date, timedelta
from django.urls import reverse

def add_expense(request):
    if request.method == "POST":
        amount = request.POST.get("amount")
        category = request.POST.get("category", "Other")
        description = request.POST.get("description", "description")
        Expense.objects.create(amount=amount, category=category, description=description,date=date.today())
        return redirect(reverse("list_expenses") + "?new=1")
    return render(request, "expenses/add.html")

def list_expenses(request):
    expenses = Expense.objects.all().order_by("-date", "-id")

    today = date.today()
    current_month = today.month
    current_year = today.year

    # --- Current Month ---
    current_month_expenses = Expense.objects.filter(
        date__year=current_year,
        date__month=current_month
    )
    total_current = current_month_expenses.aggregate(Sum("amount"))["amount__sum"] or 0
    average_current = total_current / today.day if today.day > 0 else 0

    # --- Previous Month ---
    if current_month == 1:
        prev_month = 12
        prev_year = current_year - 1
    else:
        prev_month = current_month - 1
        prev_year = current_year

    # get number of days in previous month
    first_day_this_month = date(current_year, current_month, 1)
    last_day_prev_month = first_day_this_month - timedelta(days=1)
    days_prev_month = last_day_prev_month.day

    prev_month_expenses = Expense.objects.filter(
        date__year=prev_year,
        date__month=prev_month
    )
    total_prev = prev_month_expenses.aggregate(Sum("amount"))["amount__sum"] or 0
    average_prev = total_prev / days_prev_month if days_prev_month > 0 else 0

    # Conversion to AED (still using 1 AED = 110 AMD)
    AMD_TO_AED = 110
    total_current_aed = total_current / AMD_TO_AED
    average_current_aed = average_current / AMD_TO_AED
    total_prev_aed = total_prev / AMD_TO_AED
    average_prev_aed = average_prev / AMD_TO_AED

    context = {
        "expenses": expenses,
        # current month
        "total_current": round(total_current, 2),
        "average_current": round(average_current, 2),
        "total_current_aed": round(total_current_aed, 2),
        "average_current_aed": round(average_current_aed, 2),
        # previous month
        "total_prev": round(total_prev, 2),
        "average_prev": round(average_prev, 2),
        "total_prev_aed": round(total_prev_aed, 2),
        "average_prev_aed": round(average_prev_aed, 2),
        # month names
        "current_month_name": today.strftime("%B"),
        "prev_month_name": last_day_prev_month.strftime("%B"),
    }

    return render(request, "expenses/list.html", context)


def delete_expense(request, id):
    expense = get_object_or_404(Expense, id=id)
    expense.delete()
    return redirect("list_expenses")

def edit_expense(request, id):
    expense = get_object_or_404(Expense, id=id)

    if request.method == "POST":
        expense.amount = request.POST.get("amount")
        expense.category = request.POST.get("category", expense.category) 
        expense.description = request.POST.get("description", expense.description)
        expense.save()
        return redirect("list_expenses")
    
    return render(request, "expenses/edit.html", {"expense": expense})