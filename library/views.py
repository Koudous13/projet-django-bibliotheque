import logging

from django.contrib import messages
from django.core.paginator import Paginator
from django.db import DatabaseError, connection
from django.db.models import ProtectedError, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_http_methods

from .forms import AuthorForm, BookForm, ReaderForm
from .models import Author, Book, Reader

logger = logging.getLogger(__name__)
PAGE_SIZE = 15


def _paginate(request, queryset, per_page: int = PAGE_SIZE):
    paginator = Paginator(queryset, per_page)
    return paginator.get_page(request.GET.get('page'))


@require_GET
def book_list(request):
    """Affiche la liste des livres avec recherche, filtres et pagination."""
    has_any_books = Book.objects.exists()
    books_qs = Book.objects.select_related('author').prefetch_related('readers')

    q = request.GET.get('q', '').strip()
    author_id = request.GET.get('author', '').strip()
    year = request.GET.get('year', '').strip()

    if q:
        books_qs = books_qs.filter(
            Q(title__icontains=q)
            | Q(author__last_name__icontains=q)
            | Q(author__first_name__icontains=q)
            | Q(readers__name__icontains=q)
        ).distinct()
    if author_id.isdigit():
        books_qs = books_qs.filter(author_id=int(author_id))
    if year.isdigit():
        books_qs = books_qs.filter(publication_year=int(year))

    page_obj = _paginate(request, books_qs)
    stats = {
        'books': Book.objects.count(),
        'authors': Author.objects.count(),
        'readers': Reader.objects.count(),
    }
    return render(
        request,
        'library/book_list.html',
        {
            'books': page_obj,
            'page_obj': page_obj,
            'has_any_books': has_any_books,
            'authors': Author.objects.all(),
            'stats': stats,
            'q': q,
            'selected_author': author_id,
            'selected_year': year,
            'is_filtered': bool(q or author_id or year),
        },
    )


@require_GET
def author_list(request):
    """Affiche la liste des auteurs enregistrés avec recherche et pagination."""
    has_any_authors = Author.objects.exists()
    authors_qs = Author.objects.prefetch_related('books')

    q = request.GET.get('q', '').strip()
    if q:
        authors_qs = authors_qs.filter(
            Q(last_name__icontains=q) | Q(first_name__icontains=q)
        )

    page_obj = _paginate(request, authors_qs)
    return render(
        request,
        'library/author_list.html',
        {
            'authors': page_obj,
            'page_obj': page_obj,
            'has_any_authors': has_any_authors,
            'q': q,
            'is_filtered': bool(q),
        },
    )


@require_GET
def reader_list(request):
    """Affiche la liste des lecteurs et les livres qu'ils ont lus."""
    has_any_readers = Reader.objects.exists()
    readers_qs = Reader.objects.prefetch_related('books__author')

    q = request.GET.get('q', '').strip()
    if q:
        readers_qs = readers_qs.filter(
            Q(name__icontains=q) | Q(books__title__icontains=q)
        ).distinct()

    page_obj = _paginate(request, readers_qs)
    return render(
        request,
        'library/reader_list.html',
        {
            'readers': page_obj,
            'page_obj': page_obj,
            'has_any_readers': has_any_readers,
            'q': q,
            'is_filtered': bool(q),
        },
    )


@require_http_methods(['GET', 'POST'])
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

    return render(
        request,
        'library/author_form.html',
        {'form': form, 'is_edit': False},
    )


@require_http_methods(['GET', 'POST'])
def author_update(request, pk: int):
    """Modifie un auteur existant."""
    author = get_object_or_404(Author, pk=pk)
    if request.method == 'POST':
        form = AuthorForm(request.POST, instance=author)
        if form.is_valid():
            author = form.save()
            messages.success(
                request,
                f"L'auteur « {author} » a été mis à jour.",
            )
            return redirect('library:author_list')
    else:
        form = AuthorForm(instance=author)

    return render(
        request,
        'library/author_form.html',
        {'form': form, 'is_edit': True, 'author': author},
    )


@require_http_methods(['GET', 'POST'])
def author_delete(request, pk: int):
    """Supprime un auteur s'il n'est associé à aucun livre."""
    author = get_object_or_404(Author, pk=pk)
    blocking_books = list(author.books.all())

    if request.method == 'POST':
        try:
            author_label = str(author)
            author.delete()
            messages.success(
                request,
                f"L'auteur « {author_label} » a été supprimé.",
            )
        except ProtectedError:
            messages.error(
                request,
                f"Impossible de supprimer « {author} » car il possède encore "
                'des livres enregistrés.',
            )
        return redirect('library:author_list')

    return render(
        request,
        'library/confirm_delete.html',
        {
            'object_type': "l'auteur",
            'object_label': str(author),
            'cancel_url': reverse('library:author_list'),
            'blocking_items': blocking_books,
        },
    )


@require_http_methods(['GET', 'POST'])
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
        {'form': form, 'has_authors': has_authors, 'is_edit': False},
    )


@require_http_methods(['GET', 'POST'])
def book_update(request, pk: int):
    """Modifie un livre existant."""
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            book = form.save()
            messages.success(
                request,
                f'Le livre « {book.title} » a été mis à jour.',
            )
            return redirect('library:book_list')
    else:
        form = BookForm(instance=book)

    return render(
        request,
        'library/book_form.html',
        {'form': form, 'has_authors': True, 'is_edit': True, 'book': book},
    )


@require_http_methods(['GET', 'POST'])
def book_delete(request, pk: int):
    """Supprime un livre existant."""
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        title = book.title
        book.delete()
        messages.success(
            request,
            f'Le livre « {title} » a été supprimé.',
        )
        return redirect('library:book_list')

    return render(
        request,
        'library/confirm_delete.html',
        {
            'object_type': 'le livre',
            'object_label': str(book),
            'cancel_url': reverse('library:book_list'),
            'blocking_items': [],
        },
    )


@require_http_methods(['GET', 'POST'])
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
        {'form': form, 'has_books': has_books, 'is_edit': False},
    )


@require_http_methods(['GET', 'POST'])
def reader_update(request, pk: int):
    """Modifie un lecteur et ses livres lus."""
    reader = get_object_or_404(Reader, pk=pk)
    has_books = Book.objects.exists()
    if request.method == 'POST':
        form = ReaderForm(request.POST, instance=reader)
        if form.is_valid():
            reader = form.save()
            messages.success(
                request,
                f'Le lecteur « {reader.name} » a été mis à jour.',
            )
            return redirect('library:reader_list')
    else:
        form = ReaderForm(instance=reader)

    return render(
        request,
        'library/reader_form.html',
        {
            'form': form,
            'has_books': has_books,
            'is_edit': True,
            'reader': reader,
        },
    )


@require_http_methods(['GET', 'POST'])
def reader_delete(request, pk: int):
    """Supprime un lecteur existant."""
    reader = get_object_or_404(Reader, pk=pk)
    if request.method == 'POST':
        name = reader.name
        reader.delete()
        messages.success(
            request,
            f'Le lecteur « {name} » a été supprimé.',
        )
        return redirect('library:reader_list')

    return render(
        request,
        'library/confirm_delete.html',
        {
            'object_type': 'le lecteur',
            'object_label': str(reader),
            'cancel_url': reverse('library:reader_list'),
            'blocking_items': [],
        },
    )


@require_GET
def health_check(request):
    """Vérifie l'état de l'application et de la base de données."""
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
        return JsonResponse({'status': 'ok', 'database': 'ok'})
    except DatabaseError:
        logger.exception('Health check failed during database query.')
        return JsonResponse(
            {'status': 'error', 'database': 'unavailable'},
            status=503,
        )
