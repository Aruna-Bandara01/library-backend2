from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

# Create your models here.
class User(AbstractUser):
    nic = models.CharField(max_length=12, unique=True, null=True, blank=True)
    
    USERNAME_FIELD = 'nic'
    REQUIRED_FIELDS = ['username', 'email']

    def __str__(self):
        return self.username or self.nic or "User"

class Book(models.Model):
 
 
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    published_year = models.IntegerField(blank=True, null=True)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    in_stock = models.BooleanField(default=True)


    def __str__(self):
      
        return self.title
    
    def borrow(self, user):
        """Borrow this book"""
        if not self.in_stock:
            return False, "Book not available"
        
        # Check if user already has this book
        if BookBorrow.objects.filter(user=user, book=self, returned=False).exists():
            return False, "You already have this book"
        
        # Create borrow record
        BookBorrow.objects.create(user=user, book=self)
        
        # Update stock
        self.in_stock = False
        self.save()
        
        return True, "Book borrowed successfully"
    
    def return_book(self, user):
        """Return this book"""
        borrow = BookBorrow.objects.filter(user=user, book=self, returned=False).first()
        
        if not borrow:
            return False, "You don't have this book"
        
        borrow.returned = True
        borrow.save()
        
        self.in_stock = True
        self.save()
        
        return True, "Book returned successfully"

    class Meta:
        """
        Metadata for the Book model
        """
        # Order books by creation date (newest first)
        ordering = ['-created_at']
    

class BookBorrow(models.Model):
    """Simple book borrowing tracking"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    book = models.ForeignKey('Book', on_delete=models.CASCADE)
    borrowed_date = models.DateTimeField(auto_now_add=True)
    returned = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-borrowed_date']
    
    def __str__(self):
        return f"{self.book.title} - {self.user.username}"
