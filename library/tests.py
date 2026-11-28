from django.contrib import admin
from django.test import Client, TestCase
from django.urls import reverse

from .models import Author, Book, Reader


class LibraryModelTests(TestCase):
    """Tests unitaires des modèles et de l'administration."""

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


class LibraryWorkflowTests(TestCase):
    """Tests fonctionnels de bout en bout des vues, formulaires et templates."""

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

    def test_invalid_form_submissions_render_errors(self):
        author = Author.objects.create(last_name='Camus', first_name='Albert')

        res_author = self.client.post(
            reverse('library:author_create'),
            {'last_name': '', 'first_name': ''},
        )
        self.assertEqual(res_author.status_code, 200)
        self.assertEqual(Author.objects.count(), 1)
        self.assertTrue(res_author.context['form'].errors)

        res_book = self.client.post(
            reverse('library:book_create'),
            {'title': '', 'publication_year': 3000, 'author': author.id},
        )
        self.assertEqual(res_book.status_code, 200)
        self.assertEqual(Book.objects.count(), 0)
        self.assertIn('title', res_book.context['form'].errors)
        self.assertIn('publication_year', res_book.context['form'].errors)

        res_reader = self.client.post(
            reverse('library:reader_create'),
            {'name': ''},
        )
        self.assertEqual(res_reader.status_code, 200)
        self.assertEqual(Reader.objects.count(), 0)
        self.assertIn('name', res_reader.context['form'].errors)

    def test_full_end_to_end_user_journey(self):
        # 1. Créer deux auteurs via POST et vérifier la redirection
        res_a1 = self.client.post(
            reverse('library:author_create'),
            {'last_name': 'Hugo', 'first_name': 'Victor'},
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

    def test_admin_login_page_accessible(self):
        res = self.client.get('/admin/login/')
        self.assertEqual(res.status_code, 200)
