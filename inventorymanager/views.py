# core/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login

def register_page(request):
    # If the user is already logged in, send them straight to the dashboard
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':    
        form = UserCreationForm(request.POST)
        if form.is_valid():
            # Save the new user to the database
            user = form.save()
            # Log them in automatically after registering
            login(request, user)
            return redirect('dashboard')
    else:
        # If it's a GET request, just show the empty form
        form = UserCreationForm()

    return render(request, 'register.html', {'form': form})