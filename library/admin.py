from django.contrib import admin

from .models import Author, Book, Reader


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name')
    search_fields = ('last_name', 'first_name')


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'publication_year')
    list_filter = ('publication_year', 'author')
    search_fields = ('title', 'author__last_name', 'author__first_name')


@admin.register(Reader)
class ReaderAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name', 'books__title')
    filter_horizontal = ('books',)
