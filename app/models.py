from django.db import models
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _
from django.utils.html import escape
from django.utils.safestring import mark_safe
from django.core.exceptions import ValidationError

# Define state choices
STATE_CHOICES = (
    ('Andaman & Nicobar Islands', 'Andaman & Nicobar Islands'),
    ('Andhra Pradesh', 'Andhra Pradesh'),
    ('Arunachal Pradesh', 'Arunachal Pradesh'),
    ('Assam', 'Assam'),
    ('Bihar', 'Bihar'),
    ('Chandigarh', 'Chandigarh'),
    ('Chhattisgarh', 'Chhattisgarh'),
    ('Dadra & Nagar Haveli', 'Dadra & Nagar Haveli'),
    ('Daman and Diu', 'Daman and Diu'),
)

# Customer model
class Customer(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    locality = models.CharField(max_length=200)
    city = models.CharField(max_length=50)
    zipcode = models.IntegerField()
    state = models.CharField(choices=STATE_CHOICES, max_length=50)

    def __str__(self):
        return self.name

# Define category choices
CATEGORY_CHOICES = (
    ('M', 'Mobile'),
    ('L', 'Laptop'),
    ('TW', 'Top Wear'),
    ('BW', 'Bottom Wear'),
)

# Product model
class Product(models.Model):
    title = models.CharField(max_length=100)
    selling_price = models.FloatField()
    discounted_price = models.FloatField()
    description = models.TextField()
    brand = models.CharField(max_length=100)
    category = models.CharField(choices=CATEGORY_CHOICES, max_length=2)
    product_image = models.ImageField(upload_to='productimg')

    def __str__(self):
        return f"{self.title} - {self.brand}"

    def safe_description(self):
        return mark_safe(escape(self.description))

    def clean(self):
        if self.discounted_price >= self.selling_price:
            raise ValidationError("Discounted price must be less than the selling price.")

# Cart model
class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="carts")  # Foreign key to the User model
    items = models.ManyToManyField('Product', through='CartItem')  # Use CartItem to link products to the cart
    created_at = models.DateTimeField(auto_now_add=True)  # Timestamp for when the cart was created
    updated_at = models.DateTimeField(auto_now=True)  # Timestamp for when the cart was last updated

    def __str__(self):
        return f"Cart of {self.user.username}"  # More descriptive

    def total_price(self):
        """Calculates the total price of all active items in the cart."""
        return sum(item.item_total() for item in self.cart_items.filter(active=True))

    class Meta:
        verbose_name = _("Cart")
        verbose_name_plural = _("Carts")


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="cart_items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="cart_items")  # Link to the Product
    quantity = models.PositiveIntegerField(default=1)  # Quantity of the product in the cart
    active = models.BooleanField(default=True)  # Indicates if the item is active in the cart
    created_at = models.DateTimeField(auto_now_add=True)  # Timestamp for when the item was created
    updated_at = models.DateTimeField(auto_now=True)  # Timestamp for when the item was last updated

    def __str__(self):
        return f"{self.product.title} (x{self.quantity})"
    
    def item_total(self):
        """Calculates the total price for this item based on quantity."""
        price = self.product.discounted_price if self.product.discounted_price else self.product.selling_price
        return price * self.quantity

    class Meta:
        unique_together = ('cart', 'product')
        verbose_name = _("Cart Item")
        verbose_name_plural = _("Cart Items")
# OrderPlaced model
STATUS_CHOICES = (
    ('Pending', 'Pending'),  # Add 'Pending' as a valid choice
    ('Accepted', 'Accepted'),
    ('Packed', 'Packed'),
    ('On The Way', 'On The Way'),
    ('Delivered', 'Delivered'),
    ('Cancel', 'Cancel'),
)

class OrderPlaced(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    ordered_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Pending')

    def __str__(self):
        return f"Order {self.id} - {self.status}"
