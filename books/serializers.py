from rest_framework import serializers
from .models import Book,BookBorrow
from django.contrib.auth import get_user_model

User = get_user_model()

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        
        # Add extra responses to the login response
        data['success'] = True
        data['message'] = 'Login successful'
        data['user'] = {
            'id': self.user.id,
            'nic': self.user.nic,
            'email': self.user.email,
            'first_name': self.user.first_name,
            'last_name': self.user.last_name
        }
        return data

class BookSerializer(serializers.ModelSerializer):
    """
    Serializer for Book model
    Converts Book instances to/from JSON format
    """
    
   
    days_since_published = serializers.SerializerMethodField()
    
    class Meta:
        """
        Meta class defining serializer configuration
        """
      
        model = Book
        
       
        fields = [
            'id',                  
            'title',                
            'author',               
            'description',         
            'published_year',       
            'price',                
            'in_stock',             
            'created_at',           
            'updated_at',           
            'days_since_published'  
        ]
        
       
        read_only_fields = ['created_at', 'updated_at', 'days_since_published']
        
        # Extra validation rules for fields
        extra_kwargs = {
            'title': {
                'error_messages': {
                    'blank': 'Title cannot be empty'
                }
            },
            'price': {
                'min_value': 0,  # Price cannot be negative
                'error_messages': {
                    'min_value': 'Price must be positive'
                }
            }
        }
    
    def get_days_since_published(self, obj):
        """
        Custom method to calculate days since published
        Args:
            obj: Book instance
        Returns: String indicating years since published
        """
        from datetime import datetime
        if obj.published_year:
            current_year = datetime.now().year
            years_ago = current_year - obj.published_year
            return f"{years_ago} years ago"
        return "Not specified"
    
    def validate_price(self, value):
        """
        Custom validation for price field
        Args:
            value: Price value to validate
        Returns: Validated price
        Raises: ValidationError if price is too high
        """
        if value > 1000:
            raise serializers.ValidationError("Price seems too high. Please verify.")
        return value
    
    def validate(self, data):
        """
        Object-level validation
        Args:
            data: Dictionary of all field values
        Returns: Validated data
        Raises: ValidationError if title and author are too similar
        """
       
        if 'title' in data and 'author' in data:
            if data['title'].lower() == data['author'].lower():
                raise serializers.ValidationError(
                    "Title and author cannot be identical"
                )
        return data

class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    password2 = serializers.CharField(write_only=True)       

    class Meta:
        model = User
        fields = ['nic', 'email', 'password', 'password2', 'first_name', 'last_name']
        extra_kwargs = {
            'email': {'required': False},
            'first_name': {'required': False},
            'last_name': {'required': False},
        }

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError("Passwords must match")
        return data
    
    def create(self, validated_data):
        validated_data.pop('password2')
        # Set username to nic because default UserManager expects 'username' argument
        validated_data['username'] = validated_data.get('nic')
        user = User.objects.create_user(**validated_data)
        return user

class BorrowSerializer(serializers.Serializer):
    book_id = serializers.IntegerField()

# Return Book
class ReturnSerializer(serializers.Serializer):
    book_id = serializers.IntegerField()

# Book Borrow List
class BookBorrowSerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source='book.title', read_only=True)
    book_author = serializers.CharField(source='book.author', read_only=True)
    
    class Meta:
        model = BookBorrow
        fields = ['id', 'book', 'book_title', 'book_author', 'borrowed_date', 'returned']
