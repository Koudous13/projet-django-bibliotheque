from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Author(models.Model):
    """Représente un auteur de livres."""

    last_name = models.CharField(max_length=100, verbose_name='Nom')
    first_name = models.CharField(max_length=100, verbose_name='Prénom')

    class Meta:
        ordering = ['last_name', 'first_name']
        verbose_name = 'Auteur'
        verbose_name_plural = 'Auteurs'

    def __str__(self) -> str:
        return f'{self.first_name} {self.last_name}'


class Book(models.Model):
    """Représente un livre écrit par un auteur."""

    title = models.CharField(max_length=200, verbose_name='Titre')
    publication_year = models.PositiveIntegerField(
        verbose_name='Année de publication',
        validators=[MinValueValidator(1), MaxValueValidator(2100)],
    )
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name='books',
        verbose_name='Auteur',
    )

    class Meta:
        ordering = ['title']
        verbose_name = 'Livre'
        verbose_name_plural = 'Livres'

    def __str__(self) -> str:
        return f'{self.title} ({self.publication_year})'


class Reader(models.Model):
    """Représente un lecteur associé aux livres qu'il a lus."""

    name = models.CharField(max_length=150, verbose_name='Nom')
    books = models.ManyToManyField(
        Book,
        blank=True,
        related_name='readers',
        verbose_name='Livres lus',
    )

    class Meta:
        ordering = ['name']
        verbose_name = 'Lecteur'
        verbose_name_plural = 'Lecteurs'

    def __str__(self) -> str:
        return self.name
