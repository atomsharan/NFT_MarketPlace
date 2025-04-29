from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, F
from django.db import transaction
from .models import NFCToken, NFCTransaction
from .forms import TokenCreateForm, TokenSearchForm
from accounts.models import UserProfile

def token_list(request):
    form = TokenSearchForm(request.GET)
    tokens = NFCToken.objects.filter(is_available=True)
    
    if form.is_valid():
        query = form.cleaned_data.get('query')
        category = form.cleaned_data.get('category')
        min_price = form.cleaned_data.get('min_price')
        max_price = form.cleaned_data.get('max_price')
        
        if query:
            tokens = tokens.filter(Q(name__icontains=query) | Q(description__icontains=query))
        
        if category:
            tokens = tokens.filter(category=category)
        
        if min_price is not None:
            tokens = tokens.filter(price__gte=min_price)
        
        if max_price is not None:
            tokens = tokens.filter(price__lte=max_price)
    
    return render(request, 'marketplace/token_list.html', {
        'tokens': tokens,
        'form': form
    })

def token_detail(request, pk):
    token = get_object_or_404(NFCToken, pk=pk)
    return render(request, 'marketplace/token_detail.html', {'token': token})

@login_required
def token_create(request):
    if request.method == 'POST':
        form = TokenCreateForm(request.POST, request.FILES)
        if form.is_valid():
            token = form.save(commit=False)
            token.seller = request.user
            token.save()
            messages.success(request, f"Your NFC token '{token.name}' has been created!")
            return redirect('token_detail', pk=token.pk)
    else:
        form = TokenCreateForm()
    
    return render(request, 'marketplace/token_create.html', {'form': form})

@login_required
def token_purchase(request, pk):
    token = get_object_or_404(NFCToken, pk=pk, is_available=True)
    
    # Check if the user is trying to buy their own token
    if token.seller == request.user:
        messages.error(request, "You cannot purchase your own token!")
        return redirect('token_detail', pk=token.pk)
    
    # Check if the user has enough balance
    user_profile = request.user.profile
    if user_profile.wallet_balance < token.price:
        messages.error(request, 
                      f"Insufficient funds! You need ${token.price} but have ${user_profile.wallet_balance}")
        return redirect('wallet')
    
    if request.method == 'POST':
        try:
            with transaction.atomic():
                # Update token status
                token.is_available = False
                token.save()
                
                # Deduct money from buyer's wallet
                UserProfile.objects.filter(user=request.user).update(
                    wallet_balance=F('wallet_balance') - token.price
                )
                
                # Add money to seller's wallet
                UserProfile.objects.filter(user=token.seller).update(
                    wallet_balance=F('wallet_balance') + token.price
                )
                
                # Create transaction record
                NFCTransaction.objects.create(
                    token=token,
                    buyer=request.user,
                    seller=token.seller,
                    price=token.price,
                    status='completed'
                )
                
                messages.success(request, f"Successfully purchased {token.name}!")
                return redirect('my_tokens')
        except Exception as e:
            messages.error(request, f"Transaction failed: {str(e)}")
            return redirect('token_detail', pk=token.pk)
    
    return render(request, 'marketplace/token_purchase.html', {'token': token})

@login_required
def my_tokens(request):
    purchased_tokens = NFCToken.objects.filter(
        transactions__buyer=request.user, 
        transactions__status='completed'
    ).distinct()
    
    selling_tokens = NFCToken.objects.filter(
        seller=request.user, 
        is_available=True
    )
    
    sold_tokens = NFCToken.objects.filter(
        seller=request.user, 
        is_available=False
    )
    
    return render(request, 'marketplace/my_tokens.html', {
        'purchased_tokens': purchased_tokens,
        'selling_tokens': selling_tokens,
        'sold_tokens': sold_tokens
    })

@login_required
def transaction_history(request):
    purchases = NFCTransaction.objects.filter(buyer=request.user).order_by('-timestamp')
    sales = NFCTransaction.objects.filter(seller=request.user).order_by('-timestamp')
    
    return render(request, 'marketplace/transaction_history.html', {
        'purchases': purchases,
        'sales': sales
    })