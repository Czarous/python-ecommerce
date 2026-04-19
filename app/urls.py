from django.urls import path
from app import views
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from .forms import LoginForm, MyPasswordChangeForm
from .views import ProfileView, AddressView, delete_address, cart_detail, update_cart_quantity, remove_from_cart

urlpatterns = [
    # Product Views
    path('', views.ProductView.as_view(), name="home"),
    path('product-detail/<int:pk>/', views.ProductDetailView.as_view(), name='product-detail'),
    
    # Cart Management
    path('cart_detail/', cart_detail, name='cart_detail'),
    path('add-to-cart/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:cart_id>/<str:action>/', views.update_cart_quantity, name='update_cart_quantity'),
    path('remove_from_cart/<int:cart_id>/', remove_from_cart, name='remove_from_cart'),
    path('buy/', views.buy_now, name='buy_now'),

    # User Profile and Address
    path('profile/', ProfileView.as_view(), name='profile'),
    path('address/', AddressView.as_view(), name='address'),
    path('delete_address/<int:id>/', delete_address, name='delete_address'),
    path('orders/', views.orders, name='orders'),

    # Mobile Section
    path('mobile/', views.mobile, name='mobile'),
    path('mobiledata/<str:brand>/', views.mobiledata_view, name='mobiledata'),

    # Authentication and Password Management
    path('accounts/login/', auth_views.LoginView.as_view(
        template_name='app/login.html', 
        authentication_form=LoginForm
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('changepassword/', auth_views.PasswordChangeView.as_view(
        template_name='app/changepassword.html',
        form_class=MyPasswordChangeForm,
        success_url='/passwordchangedone/'
    ), name='changepassword'),
    path('passwordchangedone/', auth_views.PasswordChangeDoneView.as_view(
        template_name='app/passwordchangedone.html'
    ), name='passwordchangedone'),

    # Password Reset
    path('password_reset/', auth_views.PasswordResetView.as_view(
        template_name='app/password_reset.html'
    ), name='password_reset'),
    path('password_reset_done/', auth_views.PasswordResetDoneView.as_view(
        template_name='app/password_reset_done.html'
    ), name='password_reset_done'),
    path('password_reset_confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='app/password_reset_confirm.html'
    ), name='password_reset_confirm'),
    path('password_reset_complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='app/password_reset_complete.html'
    ), name='password_reset_complete'),

    # Checkout and Registration
    path('checkout/', views.checkout, name='checkout'),
    path('registration/', views.CustomerRegistrationView.as_view(), name="customerregistration"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Error Handlers (optional)
# handler404 = 'app.views.custom_404_view'
# handler500 = 'app.views.custom_500_view'
