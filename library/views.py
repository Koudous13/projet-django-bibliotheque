from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import AuthorForm, BookForm, ReaderForm
from .models import Author, Book, Reader


def book_list(request):
    """Affiche la liste des livres (page d'accueil)."""
    books = Book.objects.select_related('author').prefetch_related('readers')
    return render(request, 'library/book_list.html', {'books': books})


def author_list(request):
    """Affiche la liste des auteurs enregistrés."""
    authors = Author.objects.prefetch_related('books')
    return render(request, 'library/author_list.html', {'authors': authors})


def reader_list(request):
    """Affiche la liste des lecteurs et les livres qu'ils ont lus."""
    readers = Reader.objects.prefetch_related('books__author')
    return render(request, 'library/reader_list.html', {'readers': readers})


def author_create(request):
    """Crée un nouvel auteur et redirige vers la liste des auteurs."""
    if request.method == 'POST':
        form = AuthorForm(request.POST)
        if form.is_valid():
            author = form.save()
            messages.success(
                request,
                f"L'auteur « {author} » a été ajouté avec succès.",
            )
            return redirect('library:author_list')
    else:
        form = AuthorForm()

    return render(request, 'library/author_form.html', {'form': form})


def book_create(request):
    """Crée un nouveau livre et redirige vers la liste des livres."""
    has_authors = Author.objects.exists()
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save()
            messages.success(
                request,
                f'Le livre « {book.title} » a été ajouté avec succès.',
            )
            return redirect('library:book_list')
    else:
        form = BookForm()

    return render(
        request,
        'library/book_form.html',
        {'form': form, 'has_authors': has_authors},
    )


def reader_create(request):
    """Crée un nouveau lecteur avec ses livres lus et redirige vers la liste des lecteurs."""
    has_books = Book.objects.exists()
    if request.method == 'POST':
        form = ReaderForm(request.POST)
        if form.is_valid():
            reader = form.save()
            messages.success(
                request,
                f'Le lecteur « {reader.name} » a été ajouté avec succès.',
            )
            return redirect('library:reader_list')
    else:
        form = ReaderForm()

    return render(
        request,
        'library/reader_form.html',
        {'form': form, 'has_books': has_books},
    )
