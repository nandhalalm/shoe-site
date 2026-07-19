from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from .models import Shoe, Cart, CartItem, Profile


def home(request):
    shoes = Shoe.objects.all()[:6]
    return render(request, 'home.html', {'shoes': shoes})

def shop(request):
    return render(request, 'shop.html')

def men(request):
    return render(request, 'men.html')


def shoe_detail(request, pk):
    shoe = get_object_or_404(Shoe, pk=pk)
    return render(request, 'detail.html', {'shoe': shoe})


def unified_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')

            user = authenticate(username=username, password=password)

            if user is not None:
                login(request, user)

                if user.is_staff or user.is_superuser:
                    return redirect('/admin/')

                return redirect('home')
    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('home')


@login_required
def profile_view(request):
    profile = request.user.profile
    return render(request, 'profile.html', {'profile': profile})


@login_required
def add_to_cart(request, shoe_id):
    if request.method == 'POST':
        shoe = get_object_or_404(Shoe, id=shoe_id)
        size = request.POST.get('size', 10)

        cart, created = Cart.objects.get_or_create(user=request.user)

        cart_item, item_created = CartItem.objects.get_or_create(
            cart=cart,
            shoe=shoe,
            size=size
        )

        if not item_created:
            cart_item.quantity += 1
            cart_item.save()

        return JsonResponse({
            'status': 'success',
            'message': f'{shoe.name} added to cart!',
            'cart_count': cart.items.count()
        })

    return JsonResponse({'status': 'error'}, status=400)


@login_required
def cart_view(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    return render(request, 'cart.html', {'cart': cart})


@login_required
def checkout(request):
    cart = get_object_or_404(Cart, user=request.user)

    if request.method == 'POST':
        cart.items.all().delete()
        messages.success(
            request,
            "Purchase successful! Your premium kicks are on the way."
        )
        return redirect('home')

    return render(request, 'checkout.html', {'cart': cart})
