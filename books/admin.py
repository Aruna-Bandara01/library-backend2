from django.contrib import admin
from .models import Book

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    """
    Custom configuration for Book model in Django admin
    """
    # Fields to display in list view
    list_display = ('title', 'author', 'price', 'in_stock', 'created_at')
    
    # Add filters in the right sidebar
    list_filter = ('in_stock', 'created_at', 'author')
    
    # Add search functionality
    search_fields = ('title', 'author', 'description')
    
    # Fields that can be edited directly in list view
    list_editable = ('price', 'in_stock')
    
    # Pagination
    list_per_page = 20