from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model
from .models import Book, BookBorrow
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import (
    UserRegisterSerializer, BorrowSerializer, 
    ReturnSerializer, BookBorrowSerializer, BookSerializer,
    CustomTokenObtainPairSerializer
)

User = get_user_model()

def send_socket_notification(message):
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        "library_notifications",
        {"type": "send_notification", "message": message}
    )

class BookListCreateAPIView(APIView):
    """
    Class-based view for listing and creating books
    """
    
    def get(self, request):
        """
        Handle GET request to list all books
        """
        books = Book.objects.all()
        serializer = BookSerializer(books, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        """
        Handle POST request to create a new book
        """
        serializer = BookSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BookDetailAPIView(APIView):
    """
    Class-based view for retrieving, updating and deleting a single book
    """
    
    def get_object(self, pk):
        """
        Helper method to get book or return 404
        """
        from django.shortcuts import get_object_or_404
        return get_object_or_404(Book, pk=pk)
    
    def get(self, request, pk):
        """
        Handle GET request for single book
        """
        book = self.get_object(pk)
        serializer = BookSerializer(book)
        return Response(serializer.data)
    
    def put(self, request, pk):
        """
        Handle PUT request to update book
        """
        book = self.get_object(pk)
        serializer = BookSerializer(book, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, pk):
        """
        Handle DELETE request to remove book
        """
        book = self.get_object(pk)
        book.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class RegisterView(generics.CreateAPIView):
    """User Registration"""
    queryset = User.objects.all()
    serializer_class = UserRegisterSerializer
    permission_classes = [permissions.AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Generate JWT tokens 
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'success': True,
            'message': 'User registered successfully',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            },
            'access': str(refresh.access_token),
            'refresh': str(refresh)
        }, status=status.HTTP_201_CREATED)


class CustomTokenObtainPairView(TokenObtainPairView):
    """
    Custom Token Obtain Pair View
    Returns user details along with tokens
    """
    serializer_class = CustomTokenObtainPairSerializer

class LoginView(APIView):
    """User Login"""
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        nic = request.data.get('nic')
        password = request.data.get('password')
        
        if not nic or not password:
            return Response({
                'error': 'Please provide both NIC and password'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user = authenticate(username=nic, password=password)
        
        if not user:
            return Response({
                'error': 'Invalid credentials'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'success': True,
            'message': 'Login successful',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            },
            'access': str(refresh.access_token),
            'refresh': str(refresh)
        })

class LogoutView(APIView):
    """User Logout"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if not refresh_token:
                 return Response({
                    'error': 'Refresh token is required'
                }, status=status.HTTP_400_BAD_REQUEST)

            token = RefreshToken(refresh_token)
            token.blacklist()

            return Response({
                'success': True,
                'message': 'Logged out successfully'
            })
        except Exception as e:
            return Response({
                'error': 'Invalid token'
            }, status=status.HTTP_400_BAD_REQUEST)

# ============ BOOK BORROW VIEWS ============

class BorrowBookView(APIView):
    """Borrow a Book"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = BorrowSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'error': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        book_id = serializer.validated_data['book_id']
        
        try:
            book = Book.objects.get(id=book_id)
        except Book.DoesNotExist:
            return Response({
                'error': 'Book not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        success, message = book.borrow(request.user)
        
        if success:
            send_socket_notification(f"Book '{book.title}' borrowed by {request.user.username}") 
            return Response({
                'success': True,
                'message': message,
                'book': {
                    'id': book.id,
                    'title': book.title,
                    'in_stock': book.in_stock
                }
            })
        else:
            return Response({
                'error': message
            }, status=status.HTTP_400_BAD_REQUEST)

class ReturnBookView(APIView):
    """Return a Book"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = ReturnSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'error': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        book_id = serializer.validated_data['book_id']
        
        try:
            book = Book.objects.get(id=book_id)
        except Book.DoesNotExist:
            return Response({
                'error': 'Book not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        success, message = book.return_book(request.user)
        
        if success:
            send_socket_notification(f"Book '{book.title}' returned by {request.user.username}") 
            return Response({
                'success': True,
                'message': message,
                'book': {
                    'id': book.id,
                    'title': book.title,
                    'in_stock': book.in_stock
                }
            })
        else:
            return Response({
                'error': message
            }, status=status.HTTP_400_BAD_REQUEST)

class MyBooksView(generics.ListAPIView):
    """List user's borrowed books"""
    serializer_class = BookBorrowSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return BookBorrow.objects.filter(
            user=self.request.user, 
            returned=False
        )
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        
        return Response({
            'success': True,
            'count': queryset.count(),
            'books': serializer.data
        })

class BorrowHistoryView(generics.ListAPIView):
    """List user's all borrow history"""
    serializer_class = BookBorrowSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return BookBorrow.objects.filter(user=self.request.user)
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        
        return Response({
            'success': True,
            'count': queryset.count(),
            'history': serializer.data
        })
