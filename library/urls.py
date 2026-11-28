from django.urls import path

from . import views

app_name = 'library'

urlpatterns = [
    path('', views.book_list, name='book_list'),
    path('authors/', views.author_list, name='author_list'),
    path('readers/', views.reader_list, name='reader_list'),
    path('authors/create/', views.author_create, name='author_create'),
    path('books/create/', views.book_create, name='book_create'),
    path('readers/create/', views.reader_create, name='reader_create'),
]
