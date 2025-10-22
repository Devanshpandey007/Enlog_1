# ecommerce/views.py

from rest_framework import viewsets, status
from rest_framework.views import APIView 
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db import transaction
from django.core.cache import cache
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import OrderingFilter
from django.shortcuts import render

from .models import *
from .serializers import (
    CategorySerializer, ProductSerializer, UserRegistrationSerializer, 
    UserProfileSerializer, OrderSerializer, OrderCreateSerializer
)
from .permission import IsAdminOrReadOnly


class UserRegistrationAPIView(APIView):
    """Handles user registration (POST /api/register/)."""
    permission_classes = [AllowAny]
    serializer_class = UserRegistrationSerializer

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        if serializer.is_valid():
            user = serializer.save() 
            return Response(
                {"message": "User registered successfully.", "username": user.username}, 
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class OrderPlacementAPIView(APIView):
    """Handles placing a new order (POST /api/order/place/) with stock management."""
    permission_classes = [IsAuthenticated]
    
    @transaction.atomic
    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        order_items_data = serializer.validated_data.get('order_items')
        total_price = 0
        products_to_update = []
        
        try:
            for item in order_items_data:

                product_id = item.get('product')
                quantity = item.get('quantity')
                product = Product.objects.select_for_update().get(pk=product_id)
                if product.stock < quantity:
                    raise ValueError(f"Insufficient stock for {product.name}.")

                products_to_update.append({'product': product, 'quantity': quantity})
                total_price += product.price * quantity
        
        except Product.DoesNotExist:
            return Response({"error": "Product not found."}, status=status.HTTP_404_NOT_FOUND)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


        order = Order.objects.create(user=request.user, total_price=total_price, status='PENDING')
        for item_data in products_to_update:
            OrderItem.objects.create(
                order=order, product=item_data['product'], quantity=item_data['quantity'], 
                price_at_time_of_order=item_data['product'].price
            )
            item_data['product'].stock -= item_data['quantity']
            item_data['product'].save()
            
        cache.delete_pattern('product_list_*')
        
        return Response(
            {"message": "Order placed successfully.", "order_id": order.id, "total_price": total_price},
            status=status.HTTP_201_CREATED
        )


class UserProfileView(viewsets.GenericViewSet): 
    """Allows authenticated users to view and update their profile (GET/PUT/PATCH /api/profile/)."""
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user.userprofile

    def retrieve(self, request, *args, **kwargs):

        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class CategoryViewSet(viewsets.ModelViewSet):
    """CRUD for Categories. Restricted to staff (Admin) for CUD."""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    
    @method_decorator(cache_page(60 * 60, key_prefix='category_list'))
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    def perform_create(self, serializer):
        super().perform_create(serializer)
        cache.delete('category_list')
        cache.delete_pattern('product_list_*') 

    def perform_update(self, serializer):
        super().perform_update(serializer)
        cache.delete('category_list')
        cache.delete_pattern('product_list_*') 


class ProductViewSet(viewsets.ModelViewSet):
    """Product List/CRUD with Caching, Pagination, and Filtering."""
    queryset = Product.objects.select_related('category').all()
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = {'category': ['exact'], 'price': ['lte', 'gte'], 'stock': ['gt', 'exact']}

    @method_decorator(cache_page(60 * 60, key_prefix='product_list_'))
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    def perform_create(self, serializer):
        super().perform_create(serializer)
        cache.delete_pattern('product_list_*') 

    def perform_update(self, serializer):
        super().perform_update(serializer)
       
        cache.delete_pattern('product_list_*') 
    
    def perform_destroy(self, instance):
        instance.delete()
        cache.delete_pattern('product_list_*')


class UserOrderHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    """Allows authenticated users to view their order history and details."""
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]
    queryset = Order.objects.prefetch_related('items__product') 

    def get_queryset(self):
        return self.queryset.filter(user=self.request.user).order_by('-created_at')
    

def index_view(request):
    return render(request, 'index.html') 

def auth_view(request):
    return render(request, 'auth.html')

def order_view(request):
    return render(request, 'order.html')