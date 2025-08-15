from django.urls import path
from . import views


urlpatterns = [
    path("products_list",views.product_list,name="product_list"),
    path("products/<slug:slug>",views.product_details,name="product_details"),
    path("category_list",views.category_list,name="category_list"),
    path("category/<slug:slug>",views.category_details,name="category_details"),
    path("add_to_cart",views.add_to_cart,name="add_to_cart"),
    path("update_cartitem_quantity",views.update_cartitem_quantity,name="update_cart_item_quantity"),
    path("add_review",views.add_review,name="add_review"),
    path('update_review/<int:pk>',views.update_review,name="update_review"),
    path('delete_review/<int:pk>',views.delete_review,name="delete_review"),
    path('add_to_wishlist',views.add_to_wishlist,name="add_wishlist"),
    path('delete_cartitem/<int:pk>',views.delete_cartitem,name="delete_cartitem"),
    path("search",views.product_search,name="product_search"),
    path("create_checkout_session",views.create_checkout_session,name="create_check_out"),
    path("webhook",views.my_webhook_view,name='webhook')



]
