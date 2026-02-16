from django.urls import path
from . import views
from rest_framework_simplejwt.views import (
    TokenRefreshView,
)

urlpatterns = [
    path('cbv/books/', views.BookListCreateAPIView.as_view(), name='book-list-cbv'),
    path('cbv/books/<int:pk>/', views.BookDetailAPIView.as_view(), name='book-detail-cbv'),


    path('cbv/register/', views.RegisterView.as_view(), name='register'),
    
    
    # JWT Auth
    path('cbv/login/', views.CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('cbv/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('cbv/logout/', views.LogoutView.as_view(), name='auth_logout'),
    
    # Book Borrow/Return
    path('cbv/borrow/', views.BorrowBookView.as_view(), name='borrow'),
    path('cbv/return/', views.ReturnBookView.as_view(), name='return'),
    path('cbv/my-books/', views.MyBooksView.as_view(), name='my-books'),
    path('cbv/history/', views.BorrowHistoryView.as_view(), name='history'),
]
