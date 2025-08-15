from django.http import HttpResponse
from django.shortcuts import render
from django.conf import settings
import stripe
from rest_framework.decorators import api_view
from django.contrib.auth import get_user_model
from .models import Product,Category,Cart,CartItem,Review,Wishlist,Order,OrderItem
from .serializers import CartItemSerializer,ReviewSerializer, ProductListSerializer,ProductDetailsSerializer,CategoryListSerializer,CategoryDetailsSerializer,CartSerializer,WishlistSerializer
from rest_framework.response import Response
from django.conf import settings
from django.db.models import Q
from django.views.decorators.csrf import csrf_exempt
# Create your views here.
User = get_user_model()
stripe.api_key = settings.STRIPE_SECRET_KEY
endpoint_secret = settings.WEBHOOK_SECRET


@api_view(['GET'])
def product_list(request):
    products = Product.objects.filter(featured=True)
    serializer = ProductListSerializer(products,many=True)
    return Response(serializer.data)

@api_view(['GET'])
def product_details(request,slug):
    product = Product.objects.get(slug=slug)
    serializer = ProductDetailsSerializer(product)
    return Response(serializer.data)

@api_view(['GET'])
def category_list(request):
    categories = Category.objects.all()
    serializer = CategoryListSerializer(categories,many=True)
    return Response(serializer.data)

@api_view(['GET'])
def category_details(request,slug):
    category = Category.objects.get(slug=slug)
    serializer = CategoryDetailsSerializer(category)
    return Response(serializer.data)

@api_view(["POST"])
def add_to_cart(request):
    cart_code = request.data.get("cart_code")
    product_id = request.data.get("product_id")
    cart,created = Cart.objects.get_or_create(cart_code=cart_code)
    product = Product.objects.get(id=product_id)
    cartitem,created = CartItem.objects.get_or_create(product=product,cart=cart)
    cartitem.quantity = 1
    cartitem.save()
    serializer = CartSerializer(cart)
    return Response(serializer.data)

@api_view(["PUT"])
def update_cartitem_quantity(request):
    cartitem_id = request.data.get("item_id")
    quantity = request.data.get("quantity")
    cartitem = CartItem.objects.get(id=cartitem_id)
    quantity = int(quantity)
    cartitem.quantity = quantity
    cartitem.save()
    serializer = CartItemSerializer(cartitem)
    return Response({"data":serializer.data,"message":"Cartitem updated successfully"})

@api_view(["POST"])
def add_review(request):
    product_id = request.data.get("product_id")
    email = request.data.get("email")
    rating = request.data.get("rating")
    review_text = request.data.get('review')
    product = Product.objects.get(id=product_id)
    user = User.objects.get(email=email)
    if Review.objects.filter(user=user,product=product):
        return Response("You already drop a review for this project",status=400)
    review = Review.objects.create(product=product,user=user,rating=rating,review=review_text)
    serializer = ReviewSerializer(review)
    return Response(serializer.data)

@api_view(["PUT"])
def update_review(request,pk):
    review = Review.objects.get(id=pk)
    rating = request.data.get("rating")
    review_text = request.data.get("review")
    review.rating = rating
    review.review = review_text
    review.save()
    serializer = ReviewSerializer(review)
    return Response(serializer.data,status=201)

@api_view(["DELETE"])
def delete_review(request,pk):
    review = Review.objects.get(id=pk)
    review.delete()
    return Response("Review has been deleted",status=204)

@api_view(["DELETE"])
def delete_cartitem(request,pk):
    cartitem = CartItem.objects.get(id=pk)
    cartitem.delete()
    return Response("Cartitem has been deleted",status=204)

@api_view(["POST"])
def add_to_wishlist(request):
    email = request.data.get("email")
    product_id = request.data.get("product_id")
    user = User.objects.get(email=email)
    product = Product.objects.get(id=product_id)
    wishlists = Wishlist.objects.filter(user=user,product=product)
    if wishlists:
        wishlists.delete()
        return Response("Wislist deleted successfully",status=204)
    new_wishlist = Wishlist.objects.create(user=user,product=product)
    serializer = WishlistSerializer(new_wishlist)
    return Response(serializer.data)

@api_view(["GET"])
def product_search(request):
    query = request.query_params.get("query")
    if not query:
        return Response("No query provided",status=400)
    products = Product.objects.filter(Q(name__icontains=query)|Q(description__icontains=query) | Q(category__name__icontains=query))
    serializer = ProductListSerializer(products,many=True)
    return Response(serializer.data)







@api_view(["POST"])
def create_checkout_session(request):
    cart_code = request.data.get("cart_code")
    email = request.data.get('email')
    
    # Récupération du panier
    cart = Cart.objects.get(cart_code=cart_code)
    
    
    YOUR_DOMAIN = "http://localhost:3000"
    # line_items = [
    #     {
    #         'price_data': {
    #             'currency': 'usd',
    #             'product_data': {
    #                 'name':"Food",  # Assurez-vous que le produit a un nom
    #             },
    #             'unit_amount': int(1000 * 100),  # Montant en cents
    #         },
    #         'quantity': 100,
    #     }
    # ]
    line_items = []

    for item in cart.cartitems.all():
        line_items.append({
            'price_data': {
                'currency': 'usd',
                'product_data': {
                    'name': item.product.name,  # Assurez-vous que le produit a un nom
                },
                'unit_amount': int(item.product.price) * 100,  # Montant en cents
            },
            'quantity': item.quantity,
        })
    print(len(line_items))
    if len(line_items) == 0 :
        return Response("no product in the cart",status=401)
    try:
        session = stripe.checkout.Session.create(
    line_items=line_items,
    customer_email = email,
    mode='payment',
    success_url='http://localhost:4242/success',
    cancel_url='http://localhost:4242/cancel',
    metadata={
        "cart_code":cart_code
    }
  )
    except Exception as e:
        return Response({'error': str(e)}, status=400)

    return Response({'url': session.url})

#! /usr/bin/env python3.6
# Python 3.6 or newer required.



# Replace this endpoint secret with your endpoint's unique secret
# If you are testing with the CLI, find the secret by running 'stripe listen'
# If you are using an endpoint defined with the API or dashboard, look in your webhook settings
# at https://dashboard.stripe.com/webhooks
endpoint_secret = 'whsec_...'

@csrf_exempt
def my_webhook_view(request):
    payload = request.body
    sig_header = request.META['HTTP_STRIPE_SIGNATURE']
    event=None
    try:
        event = stripe.Webhook.construct_event(payload,sig_header,endpoint_secret)
    except ValueError as e:
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError as e:
        return HttpResponse(status=400)
    if event["type"] == 'checkout.session.completed' or event["type"] == 'checkout.session.async_payment_succeeded':
        session = event["data"]["object"]
        car_code = event.get("metadata",{}).get("cart_code")
        fulfillcheckout(session=session,cart_code=car_code)

    return HttpResponse(status=200)    





def fulfillcheckout(session,cart_code):
    order = Order.objects.create(
        stripe_checkout_id = session["id"],
        amount = session(["currency"]),
        customer_email = session["customer_email"],
        status ="Paid"
    )
    cart = Cart.objects.get(cart_code=cart_code)
    cartitems = cart.cartitems.all()
    for item in cartitems:
        orderItem = OrderItem.objects.create(order= order,product=item.product,quantity=item.quantity)
    cart.delete()    
