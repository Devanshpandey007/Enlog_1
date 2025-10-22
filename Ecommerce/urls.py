from .views import *
# ecommerce/urls.py
from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,  
    TokenRefreshView,    
)
from .views import (
    UserRegistrationAPIView, 
    UserProfileView,
    CategoryViewSet, 
    ProductViewSet,
    UserOrderHistoryViewSet,
    OrderPlacementAPIView
)


urlpatterns = [

    path('', index_view, name='home'),
    path('auth/', auth_view, name='auth_page'),
    path('order-test/', order_view, name='order_page'),

    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    path('profile/', UserProfileView.as_view({'get': 'retrieve', 'put': 'update', 'patch': 'update'}), name='user-profile'),

    path('products/', 
         ProductViewSet.as_view({'get': 'list', 'post': 'create'}), 
         name='product-list'),
    

    path('products/<int:pk>/', 
         ProductViewSet.as_view({'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy'}), 
         name='product-detail'),
\
    path('categories/', 
         CategoryViewSet.as_view({'get': 'list', 'post': 'create'}), 
         name='category-list'),

    path('categories/<int:pk>/', 
         CategoryViewSet.as_view({'get': 'retrieve', 'put': 'update', 'patch': 'partial_update', 'delete': 'destroy'}), 
         name='category-detail'),


    path('order/place/', OrderPlacementAPIView.as_view(), name='order-place'),

    path('orders/', 
         UserOrderHistoryViewSet.as_view({'get': 'list'}), 
         name='order-list'),
         

    path('orders/<int:pk>/', 
         UserOrderHistoryViewSet.as_view({'get': 'retrieve'}), 
         name='order-detail'),
]