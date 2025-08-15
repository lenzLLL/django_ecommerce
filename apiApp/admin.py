from django.contrib import admin
from .models import Order,OrderItem, CustomUser,Product,Category,Cart,CartItem,ProductRating,Review,Wishlist
from django.contrib.auth.admin import UserAdmin

class CustomUserAdmin(UserAdmin):
    list_display = ("username","email","first_name","last_name")
admin.site.register(CustomUser,CustomUserAdmin)

# Register your models here.

class ProductAdmin(admin.ModelAdmin):
    list_display = ("name","price","featured")
admin.site.register(Product,ProductAdmin)

class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name","slug")
admin.site.register(Category,CategoryAdmin)

admin.site.register([Cart,CartItem,ProductRating,Review,Wishlist,Order,OrderItem])
