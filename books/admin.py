from django.contrib import admin
from .models import Book, BookBorrow, User

admin.site.register(Book)
admin.site.register(BookBorrow)
admin.site.register(User)
