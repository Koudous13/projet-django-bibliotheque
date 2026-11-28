from django import forms

from .models import Author, Book, Reader


class AuthorForm(forms.ModelForm):
    """Formulaire de création d'un auteur."""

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


class BookForm(forms.ModelForm):
    """Formulaire de création d'un livre."""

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
                    'min': 1,
                    'max': 2100,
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


class ReaderForm(forms.ModelForm):
    """Formulaire de création d'un lecteur avec sélection multiple de livres."""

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
