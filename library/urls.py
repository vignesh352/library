from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),
    
    # Books
    path('books/', views.book_list, name='book_list'),
    path('books/<int:book_id>/', views.book_detail, name='book_detail'),
    path('books/add/', views.add_book, name='add_book'),
    path('books/<int:book_id>/edit/', views.edit_book, name='edit_book'),
    path('books/<int:book_id>/delete/', views.delete_book, name='delete_book'),
    
    # Members
    path('members/', views.member_list, name='member_list'),
    path('members/<int:member_id>/', views.member_detail, name='member_detail'),
    path('members/add/', views.add_member, name='add_member'),
    path('members/<int:member_id>/edit/', views.edit_member, name='edit_member'),
    
    # Borrowing
    path('borrow/<int:book_id>/', views.borrow_book, name='borrow_book'),
    path('borrows/', views.borrow_records, name='borrow_records'),
    path('return/<int:record_id>/', views.return_book, name='return_book'),]