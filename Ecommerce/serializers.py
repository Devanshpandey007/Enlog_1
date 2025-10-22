from rest_framework import serializers
from .models import Category, Product, Order, OrderItem, UserProfile
from django.contrib.auth.models import User



class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'description']


class ProductSerializer(serializers.ModelSerializer):
  
    category_name = serializers.ReadOnlyField(source='category.name') 

    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'price', 'stock', 'is_available', 'category', 'category_name']
        read_only_fields = ['is_available'] 


class UserRegistrationSerializer(serializers.ModelSerializer):

    password2 = serializers.CharField(style={'input_type': 'password'}, write_only=True)

    class Meta:
        model = User
        fields = ['email', 'username', 'password', 'password2', 'first_name', 'last_name']
        extra_kwargs = {
            'password': {'write_only': True}
        }
    

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return data


    def create(self, validated_data):

        validated_data.pop('password2')
        
        user = User.objects.create_user(**validated_data)
        
        UserProfile.objects.create(user=user) 
        
        return user




class UserProfileSerializer(serializers.ModelSerializer):


    email = serializers.ReadOnlyField(source='user.email')
    first_name = serializers.CharField(source='user.first_name')
    last_name = serializers.CharField(source='user.last_name')

    class Meta:
        model = UserProfile
        fields = ['email', 'first_name', 'last_name', 'address', 'phone_number']
        
    def update(self, instance, validated_data):
        user_data = validated_data.pop('user')
        user = instance.user
        


        instance.address = validated_data.get('address', instance.address)
        instance.phone_number = validated_data.get('phone_number', instance.phone_number)
        instance.save()
        

        user.first_name = user_data.get('first_name', user.first_name)
        user.last_name = user_data.get('last_name', user.last_name)
        user.save()
        
        return instance




class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.ReadOnlyField(source='product.name')

    class Meta:
        model = OrderItem
        fields = ['product', 'product_name', 'quantity', 'price_at_time_of_order']
        read_only_fields = ['price_at_time_of_order'] 


class OrderSerializer(serializers.ModelSerializer):
    # Nested serializer to display all items in the order
    items = OrderItemSerializer(many=True, read_only=True)
    user = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Order
        fields = ['id', 'user', 'status', 'total_price', 'created_at', 'updated_at', 'items']
        read_only_fields = ['status', 'total_price', 'user']


class OrderCreateSerializer(serializers.ModelSerializer):
    # We accept a list of items for the order in the POST request
    order_items = serializers.ListField(
        child=serializers.DictField(
            child=serializers.IntegerField(),
        ),
        write_only=True,
        required=True
    )
    
    class Meta:
        model = Order
        fields = ['order_items', 'total_price', 'status']
        read_only_fields = ['total_price', 'status'] 

