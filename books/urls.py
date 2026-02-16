from django.urls import path
from . import views
urlpatterns = [
 path('cbv/books/', views.BookListCreateAPIView.as_view(), name='book-list-cbv'),
 path('cbv/books/<int:pk>/', views.BookDetailAPIView.as_view(), name='book-detail-cbv'),


 path('cbv/register/', views.RegisterView.as_view(), name='register'),
    path('cbv/login/', views.LoginView.as_view(), name='login'),
    path('cbv/logout/', views.LogoutView.as_view(), name='logout'),
    
    # Book Borrow/Return
    path('cbv/borrow/', views.BorrowBookView.as_view(), name='borrow'),
    path('cbv/return/', views.ReturnBookView.as_view(), name='return'),
    path('cbv/my-books/', views.MyBooksView.as_view(), name='my-books'),
    path('cbv/history/', views.BorrowHistoryView.as_view(), name='history'),
]