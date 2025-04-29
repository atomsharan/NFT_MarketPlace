from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import SignUpForm, UserProfileForm, WalletTopUpForm
from .models import UserProfile
from django.db.models import F

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=password)
            login(request, user)
            messages.success(request, f"Account created for {username}!")
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})

@login_required
def profile(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user.profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated!")
            return redirect('profile')
    else:
        form = UserProfileForm(instance=request.user.profile)
    
    context = {
        'form': form,
        'user_profile': request.user.profile
    }
    return render(request, 'accounts/profile.html', context)

@login_required
def wallet(request):
    if request.method == 'POST':
        form = WalletTopUpForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            # Process payment (in a real app, integrate with payment processor)
            # For demo, just add the amount to the wallet
            UserProfile.objects.filter(user=request.user).update(
                wallet_balance=F('wallet_balance') + amount
            )
            messages.success(request, f"Successfully added ${amount} to your wallet!")
            return redirect('wallet')
    else:
        form = WalletTopUpForm()
    
    context = {
        'form': form,
        'wallet_balance': request.user.profile.wallet_balance
    }
    return render(request, 'accounts/wallet.html', context)