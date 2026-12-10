from django.utils.http import url_has_allowed_host_and_scheme
from questions.models import Tag
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.http import HttpResponseRedirect
from .forms import LoginForm, RegisterForm, SettingsForm
from django.contrib import auth

def reg(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            return HttpResponseRedirect(reverse('index'))
    else:
        form = RegisterForm()
    return render(request, 'core/reg.html', context = {'form':form})

def login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = auth.authenticate(request, username=username, password=password)
            if user is not None:
                auth.login(request, user)
                
                next_url = request.POST.get('next') or request.GET.get('next')
                if next_url and url_has_allowed_host_and_scheme(
                    url=next_url, 
                    allowed_hosts={request.get_host()}, 
                    require_https=request.is_secure()
                ):
                    return HttpResponseRedirect(next_url)
                    
                return HttpResponseRedirect(reverse('index'))
            else:
                form.add_error(None, 'Username or password is incorrect.')
    else:
        form = LoginForm()
        
    return render(request, 'core/login.html', {'form': form})

@login_required(login_url='/login')
def setings(request):
    tags = Tag.objects.popular()
    if request.method == 'POST':
        form = SettingsForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return HttpResponseRedirect(reverse('setings'))
    else:
        form = SettingsForm(instance=request.user)
    return render(request, 'core/setings.html', context = {'popular_tags':tags, 'form': form})

def logout(request):
    auth.logout(request)
    next_url = request.GET.get('next')
    if next_url and url_has_allowed_host_and_scheme(
        url=next_url, 
        allowed_hosts={request.get_host()}, 
        require_https=request.is_secure()
    ):
        return HttpResponseRedirect(next_url)
        
    return HttpResponseRedirect(reverse('index'))

