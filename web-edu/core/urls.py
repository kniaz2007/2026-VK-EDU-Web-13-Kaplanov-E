from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login, name='login'),
    path('signup/', views.reg, name='reg'),
    path('profile/', views.setings, name='setings'),
    path('logout/', views.logout, name='logout'),
]