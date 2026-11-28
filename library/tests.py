import datetime

from django.contrib import admin
from django.core.exceptions import ValidationError
from django.test import Client, TestCase
from django.urls import reverse

from .models import Author, Book, Reader


class LibraryModelTests(TestCase):
    """Tests unitaires des modèles, contraintes d'intégrité et administration."""

    def test_model_str_and_relationships(self):
        author = Author.objects.create(last_name='Hugo', first_name='Victor')
        book = Book.objects.create(
            title='Les Misérables',
            publication_year=1862,
            author=author,
        )
        reader = Reader.objects.create(name='Alice Martin')
        reader.books.add(book)

        self.assertEqual(str(author), 'Victor Hugo')
        self.assertEqual(str(book), 'Les Misérables (1862)')
        self.assertEqual(str(reader), 'Alice Martin')
        self.assertIn(book, author.books.all())
        self.assertIn(reader, book.readers.all())
        self.assertIn(book, reader.books.all())

    def test_models_registered_in_admin(self):
        self.assertIn(Author, admin.site._registry)
        self.assertIn(Book, admin.site._registry)
        self.assertIn(Reader, admin.site._registry)

    def test_publication_year_cannot_be_in_future_or_before_1000(self):
        author = Author.objects.create(last_name='Verne', first_name='Jules')
        next_year = datetime.date.today().year + 1

        future_book = Book(
            title='Voyage futur',
            publication_year=next_year,
            author=author,
        )
        with self.assertRaises(ValidationError):
            future_book.full_clean()

        ancient_book = Book(
            title='Livre trop ancien',
            publication_year=999,
            author=author,
        )
        with self.assertRaises(ValidationError):
            ancient_book.full_clean()

    def test_invalid_names_and_whitespace_normalization(self):
        bad_author = Author(last_name='12345', first_name='@@@')
        with self.assertRaises(ValidationError):
            bad_author.full_clean()

        short_reader = Reader(name='A')
        with self.assertRaises(ValidationError):
            short_reader.full_clean()

        author = Author.objects.create(
            last_name='  Saint-Exupéry  ',
            first_name='  Antoine   de ',
        )
        self.assertEqual(author.last_name, 'Saint-Exupéry')
        self.assertEqual(author.first_name, 'Antoine de')

    def test_case_insensitive_duplicates_are_rejected(self):
        author = Author.objects.create(last_name='Hugo', first_name='Victor')
        with self.assertRaises(ValidationError):
            Author(last_name='hugo', first_name='VICTOR').full_clean()

        Book.objects.create(
            title='Les Misérables',
            publication_year=1862,
            author=author,
        )
        with self.assertRaises(ValidationError):
            Book(
                title='les misérables',
                publication_year=1862,
                author=author,
            ).full_clean()

        Reader.objects.create(name='Camille Dupont')
        with self.assertRaises(ValidationError):
            Reader(name='camille dupont').full_clean()


class LibraryWorkflowTests(TestCase):
    """Tests fonctionnels de bout en bout des vues, formulaires, CRUD et templates."""

    def test_empty_lists_display_explanatory_messages(self):
        book_res = self.client.get(reverse('library:book_list'))
        author_res = self.client.get(reverse('library:author_list'))
        reader_res = self.client.get(reverse('library:reader_list'))

        self.assertEqual(book_res.status_code, 200)
        self.assertContains(book_res, 'Aucun livre enregistré')

        self.assertEqual(author_res.status_code, 200)
        self.assertContains(author_res, 'Aucun auteur enregistré')

        self.assertEqual(reader_res.status_code, 200)
        self.assertContains(reader_res, 'Aucun lecteur enregistré')

    def test_csrf_tokens_present_on_create_forms(self):
        csrf_client = Client(enforce_csrf_checks=True)
        for url_name in (
            'library:author_create',
            'library:book_create',
            'library:reader_create',
        ):
            response = csrf_client.get(reverse(url_name))
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, 'csrfmiddlewaretoken')

    def test_invalid_form_submissions_render_errors_and_is_invalid_class(self):
        author = Author.objects.create(last_name='Camus', first_name='Albert')
        next_year = datetime.date.today().year + 1

        res_author = self.client.post(
            reverse('library:author_create'),
            {'last_name': '123', 'first_name': ''},
        )
        self.assertEqual(res_author.status_code, 200)
        self.assertEqual(Author.objects.count(), 1)
        self.assertTrue(res_author.context['form'].errors)
        self.assertContains(res_author, 'is-invalid')

        res_book = self.client.post(
            reverse('library:book_create'),
            {'title': '', 'publication_year': next_year, 'author': author.id},
        )
        self.assertEqual(res_book.status_code, 200)
        self.assertEqual(Book.objects.count(), 0)
        self.assertIn('title', res_book.context['form'].errors)
        self.assertIn('publication_year', res_book.context['form'].errors)
        self.assertContains(res_book, 'is-invalid')

        res_reader = self.client.post(
            reverse('library:reader_create'),
            {'name': '@@@'},
        )
        self.assertEqual(res_reader.status_code, 200)
        self.assertEqual(Reader.objects.count(), 0)
        self.assertIn('name', res_reader.context['form'].errors)
        self.assertContains(res_reader, 'is-invalid')

    def test_full_end_to_end_user_journey(self):
        # 1. Créer deux auteurs via POST et vérifier la redirection
        res_a1 = self.client.post(
            reverse('library:author_create'),
            {'last_name': '  Hugo ', 'first_name': ' Victor '},
        )
        self.assertRedirects(res_a1, reverse('library:author_list'))

        res_a2 = self.client.post(
            reverse('library:author_create'),
            {'last_name': 'Saint-Exupéry', 'first_name': 'Antoine de'},
        )
        self.assertRedirects(res_a2, reverse('library:author_list'))

        hugo = Author.objects.get(last_name='Hugo')
        saint_ex = Author.objects.get(last_name='Saint-Exupéry')

        # 2. Créer deux livres associés chacun à un auteur
        res_b1 = self.client.post(
            reverse('library:book_create'),
            {
                'title': 'Les Misérables',
                'publication_year': 1862,
                'author': hugo.id,
            },
        )
        self.assertRedirects(res_b1, reverse('library:book_list'))

        res_b2 = self.client.post(
            reverse('library:book_create'),
            {
                'title': 'Le Petit Prince',
                'publication_year': 1943,
                'author': saint_ex.id,
            },
        )
        self.assertRedirects(res_b2, reverse('library:book_list'))

        b1 = Book.objects.get(title='Les Misérables')
        b2 = Book.objects.get(title='Le Petit Prince')

        # 3. Créer un lecteur avec plusieurs livres et un lecteur sans livre
        res_r1 = self.client.post(
            reverse('library:reader_create'),
            {'name': 'Camille Dupont', 'books': [b1.id, b2.id]},
        )
        self.assertRedirects(res_r1, reverse('library:reader_list'))

        res_r2 = self.client.post(
            reverse('library:reader_create'),
            {'name': 'Lucas Bernard'},
        )
        self.assertRedirects(res_r2, reverse('library:reader_list'))

        # 4. Vérifier les trois pages de consultation et leurs associations
        books_page = self.client.get(reverse('library:book_list'))
        self.assertEqual(books_page.status_code, 200)
        self.assertContains(books_page, 'Les Misérables')
        self.assertContains(books_page, 'Victor Hugo')
        self.assertContains(books_page, '1862')
        self.assertContains(books_page, 'Le Petit Prince')
        self.assertContains(books_page, 'Antoine de Saint-Exupéry')
        self.assertContains(books_page, '1943')
        self.assertContains(books_page, 'Camille Dupont')

        authors_page = self.client.get(reverse('library:author_list'))
        self.assertEqual(authors_page.status_code, 200)
        self.assertContains(authors_page, 'Hugo')
        self.assertContains(authors_page, 'Victor')
        self.assertContains(authors_page, 'Saint-Exupéry')
        self.assertContains(authors_page, 'Antoine de')

        readers_page = self.client.get(reverse('library:reader_list'))
        self.assertEqual(readers_page.status_code, 200)
        self.assertContains(readers_page, 'Camille Dupont')
        self.assertContains(readers_page, 'Les Misérables')
        self.assertContains(readers_page, 'Le Petit Prince')
        self.assertContains(readers_page, 'Lucas Bernard')
        self.assertContains(
            readers_page,
            "Ce lecteur n'est associé à aucun livre pour le moment.",
        )

    def test_update_and_protected_delete_crud(self):
        author = Author.objects.create(last_name='Zola', first_name='Émile')
        book = Book.objects.create(
            title='Germinal',
            publication_year=1885,
            author=author,
        )
        reader = Reader.objects.create(name='Nadia Morel')

        # Edition du lecteur pour lui associer le livre
        res_edit_reader = self.client.post(
            reverse('library:reader_update', args=[reader.pk]),
            {'name': 'Nadia Morel', 'books': [book.pk]},
        )
        self.assertRedirects(res_edit_reader, reverse('library:reader_list'))
        self.assertIn(book, reader.books.all())

        # Edition du livre
        res_edit_book = self.client.post(
            reverse('library:book_update', args=[book.pk]),
            {
                'title': 'Germinal (Édition revue)',
                'publication_year': 1885,
                'author': author.pk,
            },
        )
        self.assertRedirects(res_edit_book, reverse('library:book_list'))
        book.refresh_from_db()
        self.assertEqual(book.title, 'Germinal (Édition revue)')

        # Edition de l'auteur
        res_edit_author = self.client.post(
            reverse('library:author_update', args=[author.pk]),
            {'last_name': 'Zola', 'first_name': 'Emile'},
        )
        self.assertRedirects(res_edit_author, reverse('library:author_list'))
        author.refresh_from_db()
        self.assertEqual(author.first_name, 'Emile')

        # Tentative de suppression d'auteur bloqué par PROTECT
        res_del_get = self.client.get(
            reverse('library:author_delete', args=[author.pk])
        )
        self.assertEqual(res_del_get.status_code, 200)
        self.assertContains(res_del_get, 'Impossible de supprimer')

        res_del_post = self.client.post(
            reverse('library:author_delete', args=[author.pk])
        )
        self.assertRedirects(res_del_post, reverse('library:author_list'))
        self.assertTrue(Author.objects.filter(pk=author.pk).exists())

        # Suppression du lecteur et du livre, puis suppression réussie de l'auteur
        self.assertRedirects(
            self.client.post(reverse('library:reader_delete', args=[reader.pk])),
            reverse('library:reader_list'),
        )
        self.assertRedirects(
            self.client.post(reverse('library:book_delete', args=[book.pk])),
            reverse('library:book_list'),
        )
        self.assertRedirects(
            self.client.post(reverse('library:author_delete', args=[author.pk])),
            reverse('library:author_list'),
        )
        self.assertFalse(Author.objects.filter(pk=author.pk).exists())

    def test_search_filters_and_pagination(self):
        author1 = Author.objects.create(last_name='Hugo', first_name='Victor')
        author2 = Author.objects.create(last_name='Camus', first_name='Albert')

        for idx in range(16):
            Book.objects.create(
                title=f'Ouvrage {idx:02d}',
                publication_year=1900 + idx,
                author=author1 if idx < 15 else author2,
            )

        page1 = self.client.get(reverse('library:book_list'))
        self.assertEqual(len(page1.context['books']), 15)

        page2 = self.client.get(reverse('library:book_list'), {'page': 2})
        self.assertEqual(len(page2.context['books']), 1)
        self.assertContains(page2, 'Ouvrage 15')

        filtered = self.client.get(
            reverse('library:book_list'),
            {'q': 'Ouvrage 15', 'author': author2.pk, 'year': 1915},
        )
        self.assertEqual(len(filtered.context['books']), 1)
        self.assertContains(filtered, 'Ouvrage 15')

        no_match = self.client.get(
            reverse('library:book_list'),
            {'q': 'Inexistant'},
        )
        self.assertContains(
            no_match,
            'Aucun livre ne correspond à votre recherche',
        )

    def test_http_method_restrictions_health_and_admin(self):
        self.assertEqual(
            self.client.post(reverse('library:book_list')).status_code,
            405,
        )

        health_res = self.client.get(reverse('library:health_check'))
        self.assertEqual(health_res.status_code, 200)
        self.assertEqual(
            health_res.json(),
            {'status': 'ok', 'database': 'ok'},
        )

        admin_res = self.client.get('/admin/login/')
        self.assertEqual(admin_res.status_code, 200)
