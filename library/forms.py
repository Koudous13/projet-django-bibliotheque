from django import forms

from .models import (
    Author,
    Book,
    Reader,
    current_year,
    normalize_whitespace,
)


class BootstrapFormMixin:
    """Ajoute automatiquement la classe Bootstrap is-invalid aux champs en erreur."""

    def full_clean(self) -> None:
        super().full_clean()
        if not self._errors:
            return
        for field_name in self._errors:
            if field_name in self.fields:
                widget = self.fields[field_name].widget
                existing = widget.attrs.get('class', '')
                classes = existing.split()
                if 'is-invalid' not in classes:
                    classes.append('is-invalid')
                widget.attrs['class'] = ' '.join(classes)


class AuthorForm(BootstrapFormMixin, forms.ModelForm):
    """Formulaire de création et d'édition d'un auteur."""

    class Meta:
        model = Author
        fields = ['last_name', 'first_name']
        widgets = {
            'last_name': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Ex. Hugo',
                }
            ),
            'first_name': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Ex. Victor',
                }
            ),
        }

    def clean_last_name(self) -> str:
        return normalize_whitespace(self.cleaned_data['last_name'])

    def clean_first_name(self) -> str:
        return normalize_whitespace(self.cleaned_data['first_name'])


class BookForm(BootstrapFormMixin, forms.ModelForm):
    """Formulaire de création et d'édition d'un livre."""

    class Meta:
        model = Book
        fields = ['title', 'publication_year', 'author']
        widgets = {
            'title': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Ex. Les Misérables',
                }
            ),
            'publication_year': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Ex. 1862',
                    'min': 1000,
                }
            ),
            'author': forms.Select(
                attrs={
                    'class': 'form-select',
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['author'].empty_label = 'Sélectionnez un auteur'
        self.fields['publication_year'].widget.attrs.update(
            {
                'min': 1000,
                'max': current_year(),
            }
        )

    def clean_title(self) -> str:
        return normalize_whitespace(self.cleaned_data['title'])


class ReaderForm(BootstrapFormMixin, forms.ModelForm):
    """Formulaire de création et d'édition d'un lecteur."""

    books = forms.ModelMultipleChoiceField(
        queryset=Book.objects.select_related('author').all(),
        required=False,
        label='Livres lus',
        widget=forms.CheckboxSelectMultiple(
            attrs={'class': 'form-check-input'}
        ),
    )

    class Meta:
        model = Reader
        fields = ['name', 'books']
        widgets = {
            'name': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Ex. Camille Dupont',
                }
            ),
        }

    def clean_name(self) -> str:
        return normalize_whitespace(self.cleaned_data['name'])
