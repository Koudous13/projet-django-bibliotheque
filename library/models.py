import datetime
import re

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models.functions import Lower


def normalize_whitespace(value: str) -> str:
    """Supprime les espaces superflus en début, fin et milieu de chaîne."""
    return ' '.join(value.split())


def current_year() -> int:
    """Retourne l'année civile courante."""
    return datetime.date.today().year


def validate_person_name(value: str) -> None:
    """Valide qu'un nom/prénom contient des caractères alphabétiques valides."""
    cleaned = normalize_whitespace(value)
    if len(cleaned) < 2:
        raise ValidationError(
            'Ce champ doit contenir au moins 2 caractères.'
        )
    if not re.fullmatch(r"[A-Za-zÀ-ÖØ-öø-ÿŒœŸ'’.\-\s]+", cleaned) or not any(
        char.isalpha() for char in cleaned
    ):
        raise ValidationError(
            'Ce nom ne doit contenir que des lettres, espaces, tirets, '
            'apostrophes ou points.'
        )


def validate_book_title(value: str) -> None:
    """Valide qu'un titre contient au moins 2 caractères alphanumériques."""
    cleaned = normalize_whitespace(value)
    if len(cleaned) < 2 or not any(char.isalnum() for char in cleaned):
        raise ValidationError(
            'Le titre doit contenir au moins 2 caractères valides.'
        )


def validate_publication_year(value: int) -> None:
    """Valide que l'année de publication est comprise entre 1000 et aujourd'hui."""
    max_year = current_year()
    if value < 1000:
        raise ValidationError(
            "L'année de publication doit être supérieure ou égale à 1000."
        )
    if value > max_year:
        raise ValidationError(
            f"L'année de publication ne peut pas dépasser l'année en cours ({max_year})."
        )


class Author(models.Model):
    """Représente un auteur de livres."""

    last_name = models.CharField(
        max_length=100,
        verbose_name='Nom',
        validators=[validate_person_name],
    )
    first_name = models.CharField(
        max_length=100,
        verbose_name='Prénom',
        validators=[validate_person_name],
    )

    class Meta:
        ordering = ['last_name', 'first_name']
        verbose_name = 'Auteur'
        verbose_name_plural = 'Auteurs'
        constraints = [
            models.UniqueConstraint(
                Lower('last_name'),
                Lower('first_name'),
                name='unique_author_full_name_ci',
            )
        ]
        indexes = [
            models.Index(
                fields=['last_name', 'first_name'],
                name='idx_author_full_name',
            )
        ]

    def clean(self) -> None:
        super().clean()
        if self.last_name:
            self.last_name = normalize_whitespace(self.last_name)
        if self.first_name:
            self.first_name = normalize_whitespace(self.first_name)
        if self.last_name and self.first_name:
            duplicate = (
                Author.objects.filter(
                    last_name__iexact=self.last_name,
                    first_name__iexact=self.first_name,
                )
                .exclude(pk=self.pk)
                .exists()
            )
            if duplicate:
                raise ValidationError(
                    'Un auteur avec ce nom et ce prénom existe déjà.'
                )

    def save(self, *args, **kwargs) -> None:
        if self.last_name:
            self.last_name = normalize_whitespace(self.last_name)
        if self.first_name:
            self.first_name = normalize_whitespace(self.first_name)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f'{self.first_name} {self.last_name}'


class Book(models.Model):
    """Représente un livre écrit par un auteur."""

    title = models.CharField(
        max_length=200,
        verbose_name='Titre',
        validators=[validate_book_title],
    )
    publication_year = models.PositiveIntegerField(
        verbose_name='Année de publication',
        validators=[validate_publication_year],
    )
    author = models.ForeignKey(
        Author,
        on_delete=models.PROTECT,
        related_name='books',
        verbose_name='Auteur',
    )

    class Meta:
        ordering = ['title']
        verbose_name = 'Livre'
        verbose_name_plural = 'Livres'
        constraints = [
            models.UniqueConstraint(
                Lower('title'),
                'author',
                'publication_year',
                name='unique_book_per_author_year_ci',
            )
        ]
        indexes = [
            models.Index(fields=['title'], name='idx_book_title'),
            models.Index(fields=['publication_year'], name='idx_book_pub_year'),
        ]

    def clean(self) -> None:
        super().clean()
        if self.title:
            self.title = normalize_whitespace(self.title)
        if self.title and self.author_id and self.publication_year is not None:
            duplicate = (
                Book.objects.filter(
                    title__iexact=self.title,
                    author_id=self.author_id,
                    publication_year=self.publication_year,
                )
                .exclude(pk=self.pk)
                .exists()
            )
            if duplicate:
                raise ValidationError(
                    'Ce livre est déjà enregistré pour cet auteur et cette année.'
                )

    def save(self, *args, **kwargs) -> None:
        if self.title:
            self.title = normalize_whitespace(self.title)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f'{self.title} ({self.publication_year})'


class Reader(models.Model):
    """Représente un lecteur associé aux livres qu'il a lus."""

    name = models.CharField(
        max_length=150,
        verbose_name='Nom',
        validators=[validate_person_name],
    )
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
        constraints = [
            models.UniqueConstraint(
                Lower('name'),
                name='unique_reader_name_ci',
            )
        ]
        indexes = [
            models.Index(fields=['name'], name='idx_reader_name'),
        ]

    def clean(self) -> None:
        super().clean()
        if self.name:
            self.name = normalize_whitespace(self.name)
        if self.name:
            duplicate = (
                Reader.objects.filter(name__iexact=self.name)
                .exclude(pk=self.pk)
                .exists()
            )
            if duplicate:
                raise ValidationError(
                    'Un lecteur portant ce nom existe déjà.'
                )

    def save(self, *args, **kwargs) -> None:
        if self.name:
            self.name = normalize_whitespace(self.name)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.name
