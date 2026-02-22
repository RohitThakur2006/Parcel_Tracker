from django.shortcuts import render
from .models import Package

def dashboard(request):
    packages=Package.objects.all()
    return render(request, 'tracker/dashboard.html', {'packages': packages})
