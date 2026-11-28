from django.contrib import admin
from django.db.models import Count

from .models import Author, Book, Reader


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name', 'book_count')
    search_fields = ('last_name', 'first_name')

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .annotate(_book_count=Count('books', distinct=True))
        )

    @admin.display(ordering='_book_count', description='Nombre de livres')
    def book_count(self, obj) -> int:
        return obj._book_count


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'publication_year')
    list_filter = ('publication_year', 'author')
    search_fields = ('title', 'author__last_name', 'author__first_name')


@admin.register(Reader)
class ReaderAdmin(admin.ModelAdmin):
    list_display = ('name', 'book_count')
    search_fields = ('name', 'books__title')
    filter_horizontal = ('books',)

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .annotate(_book_count=Count('books', distinct=True))
        )

    @admin.display(ordering='_book_count', description='Livres lus')
    def book_count(self, obj) -> int:
        return obj._book_count
