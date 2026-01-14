from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q, Count
from django.utils import timezone
from datetime import timedelta
from .models import Book, Member, BorrowRecord


def dashboard(request):
    """Dashboard view with statistics"""
    total_books = Book.objects.aggregate(total=Count('id'))['total']
    total_members = Member.objects.filter(is_active=True).count()
    active_borrows = BorrowRecord.objects.filter(is_returned=False).count()
    overdue_books = BorrowRecord.objects.filter(
        is_returned=False, 
        due_date__lt=timezone.now().date()
    ).count()
    
    recent_borrows = BorrowRecord.objects.select_related('book', 'member')[:5]
    
    context = {
        'total_books': total_books,
        'total_members': total_members,
        'active_borrows': active_borrows,
        'overdue_books': overdue_books,
        'recent_borrows': recent_borrows,
    }
    return render(request, 'library/dashboard.html', context)


def book_list(request):
    """List all books with search and filter functionality"""
    books = Book.objects.all()
    
    search_query = request.GET.get('search', '')
    category_filter = request.GET.get('category', '')
    
    if search_query:
        books = books.filter(
            Q(title__icontains=search_query) | 
            Q(author__icontains=search_query) |
            Q(isbn__icontains=search_query)
        )
    
    if category_filter:
        books = books.filter(category=category_filter)
    
    # Calculate progress width for each book
    for book in books:
        book.progress_width = (book.available_copies / book.quantity * 100) if book.quantity > 0 else 0
    
    categories = Book.objects.values_list('category', flat=True).distinct()
    
    return render(request, 'library/book_list.html', {
        'books': books,
        'search_query': search_query,
        'categories': categories,
        'selected_category': category_filter,
    })


def book_detail(request, book_id):
    """View book details and borrowing history"""
    book = get_object_or_404(Book, id=book_id)
    borrow_history = BorrowRecord.objects.filter(book=book).select_related('member')
    
    return render(request, 'library/book_detail.html', {
        'book': book,
        'borrow_history': borrow_history,
    })


def add_book(request):
    """Add a new book to the library"""
    if request.method == 'POST':
        title = request.POST.get('title')
        author = request.POST.get('author')
        isbn = request.POST.get('isbn')
        quantity = request.POST.get('quantity')
        publication_year = request.POST.get('publication_year')
        category = request.POST.get('category', 'General')
        
        if Book.objects.filter(isbn=isbn).exists():
            messages.error(request, 'Book with this ISBN already exists!')
        else:
            book = Book.objects.create(
                title=title,
                author=author,
                isbn=isbn,
                quantity=int(quantity),
                available_copies=int(quantity),
                publication_year=int(publication_year) if publication_year else None,
                category=category
            )
            messages.success(request, f'Book "{book.title}" added successfully!')
            return redirect('book_detail', book_id=book.id)
    
    categories = Book.objects.values_list('category', flat=True).distinct()
    return render(request, 'library/add_book.html', {'categories': categories})


def edit_book(request, book_id):
    """Edit an existing book"""
    book = get_object_or_404(Book, id=book_id)
    
    if request.method == 'POST':
        book.title = request.POST.get('title', book.title)
        book.author = request.POST.get('author', book.author)
        book.quantity = int(request.POST.get('quantity', book.quantity))
        book.publication_year = int(request.POST.get('publication_year')) if request.POST.get('publication_year') else None
        book.category = request.POST.get('category', book.category)
        book.save()
        
        messages.success(request, 'Book updated successfully!')
        return redirect('book_detail', book_id=book.id)
    
    categories = Book.objects.values_list('category', flat=True).distinct()
    return render(request, 'library/edit_book.html', {
        'book': book,
        'categories': categories,
    })


def delete_book(request, book_id):
    """Delete a book from the library"""
    book = get_object_or_404(Book, id=book_id)
    if request.method == 'POST':
        book.delete()
        messages.success(request, 'Book deleted successfully!')
        return redirect('book_list')
    
    return render(request, 'library/confirm_delete.html', {'book': book})


def member_list(request):
    """List all members with search functionality"""
    members = Member.objects.all()
    
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    
    if search_query:
        members = members.filter(
            Q(name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query)
        )
    
    if status_filter:
        members = members.filter(is_active=(status_filter == 'active'))
    
    return render(request, 'library/member_list.html', {
        'members': members,
        'search_query': search_query,
        'status_filter': status_filter,
    })


def member_detail(request, member_id):
    """View member details and borrowing history"""
    member = get_object_or_404(Member, id=member_id)
    borrow_records = BorrowRecord.objects.filter(member=member).select_related('book')
    active_borrows = borrow_records.filter(is_returned=False)
    overdue_borrows = borrow_records.filter(is_returned=False, due_date__lt=timezone.now().date())
    
    return render(request, 'library/member_detail.html', {
        'member': member,
        'borrow_records': borrow_records,
        'active_borrows': active_borrows,
        'overdue_borrows': overdue_borrows,
    })


def add_member(request):
    """Add a new member to the library"""
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone', '')
        address = request.POST.get('address', '')
        
        if Member.objects.filter(email=email).exists():
            messages.error(request, 'Member with this email already exists!')
        else:
            member = Member.objects.create(
                name=name,
                email=email,
                phone=phone,
                address=address,
                is_active=True
            )
            messages.success(request, f'Member "{member.name}" added successfully!')
            return redirect('member_detail', member_id=member.id)
    
    return render(request, 'library/add_member.html')


def edit_member(request, member_id):
    """Edit an existing member"""
    member = get_object_or_404(Member, id=member_id)
    
    if request.method == 'POST':
        member.name = request.POST.get('name', member.name)
        member.email = request.POST.get('email', member.email)
        member.phone = request.POST.get('phone', member.phone)
        member.address = request.POST.get('address', member.address)
        member.is_active = request.POST.get('is_active') == 'on'
        member.save()
        
        messages.success(request, 'Member updated successfully!')
        return redirect('member_detail', member_id=member.id)
    
    return render(request, 'library/edit_member.html', {'member': member})


def borrow_book(request, book_id):
    """Borrow a book"""
    book = get_object_or_404(Book, id=book_id)
    
    if request.method == 'POST':
        member_id = request.POST.get('member_id')
        member = get_object_or_404(Member, id=member_id)
        
        if book.available_copies <= 0:
            messages.error(request, 'No copies available for this book!')
        else:
            due_date = timezone.now().date() + timedelta(days=14)
            BorrowRecord.objects.create(
                book=book,
                member=member,
                due_date=due_date
            )
            book.available_copies -= 1
            book.save()
            
            messages.success(request, f'Book borrowed successfully! Due date: {due_date}')
            return redirect('borrow_records')
    
    members = Member.objects.filter(is_active=True)
    return render(request, 'library/borrow_book.html', {
        'book': book,
        'members': members,
    })


def borrow_records(request):
    """View all borrowing records"""
    records = BorrowRecord.objects.select_related('book', 'member').all()
    
    filter_type = request.GET.get('filter', '')
    search_query = request.GET.get('search', '')
    
    if filter_type == 'active':
        records = records.filter(is_returned=False)
    elif filter_type == 'returned':
        records = records.filter(is_returned=True)
    elif filter_type == 'overdue':
        records = records.filter(is_returned=False, due_date__lt=timezone.now().date())
    
    if search_query:
        records = records.filter(
            Q(book__title__icontains=search_query) |
            Q(member__name__icontains=search_query)
        )
    
    return render(request, 'library/borrow_records.html', {
        'records': records,
        'filter_type': filter_type,
        'search_query': search_query,
    })


def return_book(request, record_id):
    """Return a borrowed book"""
    record = get_object_or_404(BorrowRecord, id=record_id)
    
    if request.method == 'POST':
        record.return_date = timezone.now().date()
        record.is_returned = True
        record.save()
        
        record.book.available_copies += 1
        record.book.save()
        
        messages.success(request, f'Book returned successfully!')
        return redirect('borrow_records')
    
    return render(request, 'library/confirm_return.html', {'record': record})

        