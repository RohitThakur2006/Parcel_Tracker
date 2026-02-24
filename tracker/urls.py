from django.urls import path
from . import views

urlpatterns =[
    path('api/packages/',  views.dashboard, name='dashboard'),
    path('api/packages/<int:pk>/', views.package_detail, name='package_detail')
]