from django.contrib import admin
from .models import Customer, Product, Cart, OrderPlaced, CartItem

@admin.register(Customer)
class CustomerModelAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'name', 'locality', 'city', 'zipcode', 'state']
    search_fields = ['name', 'city', 'state']  # Allow searching by name, city, and state
    list_filter = ['state', 'city']  # Filter by state and city for easier navigation

@admin.register(Product)
class ProductModelAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'brand', 'category', 'selling_price', 'discounted_price', 'description', 'product_image']
    search_fields = ['title', 'brand', 'category']  # Search by title, brand, and category
    list_filter = ['brand', 'category']  # Filter by brand and category
    ordering = ['title']  # Order products alphabetically by title

class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 1  # Number of empty forms to display for adding new items

@admin.register(Cart)
class CartModelAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'get_items_count', 'created_at', 'updated_at']
    inlines = [CartItemInline]  # Show CartItem inline within Cart
    list_filter = ['user']  # Filter by user for quick navigation
    search_fields = ['user__username']  # Search carts by username

    def get_items_count(self, obj):
        return obj.cart_items.count()
    get_items_count.short_description = 'Items Count'  # Rename for display in the admin

@admin.register(OrderPlaced)
class OrderPlacedModelAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'customer', 'product', 'quantity', 'ordered_date', 'status']
    search_fields = ['user__username', 'customer__name', 'product__title']  # Search by user, customer, and product
    list_filter = ['status', 'ordered_date']  # Filter by order status and date for quick filtering
    ordering = ['-ordered_date']  # Order by most recent orders first
    list_editable = ['status']  # Allow quick editing of the order status

    def total_price(self, obj):
        return obj.quantity * (obj.product.discounted_price if obj.product.discounted_price else obj.product.selling_price)
    total_price.short_description = 'Total Price'
