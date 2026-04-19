from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_protect
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.views import View
from .forms import CustomerRegistrationForm, CustomerProfileForm, MyPasswordChangeForm
from .models import Customer, Product, Cart, OrderPlaced, CartItem

# Product listing view
class ProductView(View):
    def get(self, request):
        context = {
            'topwears': Product.objects.filter(category='TW').order_by('id'),
            'bottomwears': Product.objects.filter(category='BW').order_by('id'),
            'mobiles': Product.objects.filter(category='M').order_by('id'),
        }
        return render(request, 'app/home.html', context)

# Product detail view
class ProductDetailView(View):
    def get(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        return render(request, 'app/productdetail.html', {'product': product})

@login_required(login_url='/accounts/login/')
def add_to_cart(request):
    if request.method == "POST":
        prod_id = request.POST.get('prod_id')
        if prod_id:
            product = get_object_or_404(Product, id=prod_id)

            # Check if user already has this product in their cart
            cart_item = CartItem.objects.filter(cart__user=request.user, product=product).first()

            if cart_item:
                cart_item.quantity += 1
                cart_item.save()
            else:
                cart, created = Cart.objects.get_or_create(user=request.user)
                CartItem.objects.create(cart=cart, product=product, quantity=1)

            messages.success(request, "Product added to cart successfully!")
            return redirect('cart_detail')   # <— keep this

        messages.error(request, "Product ID is missing.")
        return redirect('home')  # <— safe fallback

    return redirect('home')  # <— NOT add_to_cart


@login_required(login_url='/accounts/login/')
def cart_detail(request):
    # Get all carts for the user and pick the latest
    cart = Cart.objects.filter(user=request.user).order_by('-created_at').first()
    
    if not cart:
        # If no cart exists, create one
        cart = Cart.objects.create(user=request.user)

    cart_items = CartItem.objects.filter(cart=cart)

    total_price = 0
    total_discount = 0

    for item in cart_items:
        product = item.product
        selling = product.selling_price
        discounted = product.discounted_price or selling

        total_price += selling * item.quantity
        total_discount += discounted * item.quantity

        return render(request, 'app/cart_detail.html', {
            'cart_items': cart_items,
            'total_price': total_price,
            'total_discount': total_discount,
        })


@csrf_protect  # Enforce CSRF protection
@login_required(login_url='/accounts/login/')
def update_cart_quantity(request, cart_id, action):
    if request.method == 'POST':
        # Get the cart item
        cart = get_object_or_404(Cart, id=cart_id)

        # Validate action parameter
        if action not in ['increase', 'decrease']:
            return JsonResponse({'success': False, 'error': 'Invalid action parameter'})

        # Update the quantity based on the action
        if action == 'increase':
            cart.quantity += 1
        elif action == 'decrease' and cart.quantity > 1:
            cart.quantity -= 1

        cart.save()

        # Recalculate total price for the current user
        total_price = sum(item.product.selling_price * item.quantity for item in Cart.objects.filter(user=request.user))

        # Return a successful response with updated data
        return JsonResponse({
            'success': True,
            'new_quantity': cart.quantity,
            'total_price': total_price,
        })

    # If the request is not POST
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@login_required(login_url='/accounts/login/')
def remove_from_cart(request, cart_id):
    cart_item = get_object_or_404(Cart, id=cart_id, user=request.user)
    cart_item.delete()
    return redirect('cart_detail')

# Buy Now view
def buy_now(request):
    return render(request, 'app/buynow.html')



# Profile view
class ProfileView(View):
    def get(self, request):
        form = CustomerProfileForm()
        customers = Customer.objects.filter(user=request.user)
        return render(request, 'app/profile.html', {'form': form, 'customers': customers, 'active': 'profile'})

    def post(self, request):
        form = CustomerProfileForm(request.POST)
        customer_id = request.POST.get('customer_id')
        if form.is_valid():
            customer = Customer.objects.filter(id=customer_id, user=request.user).first() if customer_id else None
            if customer:
                for field, value in form.cleaned_data.items():
                    setattr(customer, field, value)
                customer.save()
                messages.success(request, 'Profile updated successfully.')
            else:
                Customer.objects.create(user=request.user, **form.cleaned_data)
                messages.success(request, 'New profile created successfully.')
            return redirect('profile')

        customers = Customer.objects.filter(user=request.user)
        return render(request, 'app/profile.html', {'form': form, 'customers': customers, 'active': 'profile'})


# Address management view
class AddressView(View):
    def get(self, request):
        form = CustomerProfileForm()
        addresses = Customer.objects.filter(user=request.user)
        return render(request, 'app/address.html', {'form': form, 'add': addresses, 'active': 'address'})

    def post(self, request):
        form = CustomerProfileForm(request.POST)
        customer_id = request.POST.get('customer_id')
        if form.is_valid():
            customer = Customer.objects.filter(id=customer_id, user=request.user).first() if customer_id else None
            if customer:
                for field, value in form.cleaned_data.items():
                    setattr(customer, field, value)
                customer.save()
                messages.success(request, 'Address updated successfully.')
            else:
                Customer.objects.create(user=request.user, **form.cleaned_data)
                messages.success(request, 'New address created successfully.')
            return redirect('address')

        addresses = Customer.objects.filter(user=request.user)
        return render(request, 'app/address.html', {'form': form, 'add': addresses, 'active': 'address'})


def delete_address(request, id):
    get_object_or_404(Customer, id=id, user=request.user).delete()
    messages.success(request, 'Address deleted successfully.')
    return redirect('address')

def orders(request):
    return render(request, 'app/orders.html')

class CustomPasswordChangeView(auth_views.PasswordChangeView):
    template_name = 'app/changepassword.html'
    form_class = MyPasswordChangeForm
    success_url = '/accounts/login/'

    def form_valid(self, form):
        messages.success(self.request, "Password changed successfully!")
        return super().form_valid(form)

def mobile(request, data=None):
    mobiles = Product.objects.filter(category='M')
    if data:
        if data in ['Redmi', 'Samsung']:
            mobiles = mobiles.filter(brand=data)
        elif data == 'below':
            mobiles = mobiles.filter(discounted_price__lt=10000)
        elif data == 'above':
            mobiles = mobiles.filter(discounted_price__gt=10000)
    return render(request, 'app/mobile.html', {'mobiles': mobiles})
def mobiledata_view(request, brand):
    # Filter products based on the brand or other parameters here
    # For example, you might filter by 'Redmi', 'Samsung', etc.
    mobiles = Product.objects.filter(brand=brand)  # Adjust this according to your models
    return render(request, 'mobile.html', {'mobiles': mobiles})

class CustomerRegistrationView(View):
    def get(self, request):
        form = CustomerRegistrationForm()
        return render(request, 'app/customerregistration.html', {'form': form})

    def post(self, request):
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Congratulations! Registered successfully.')
            return redirect('home')
        return render(request, 'app/customerregistration.html', {'form': form})

def checkout(request):
    return render(request, 'app/checkout.html')
