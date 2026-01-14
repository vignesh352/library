from django.contrib import admin
from .models import Book, Member, BorrowRecord


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'isbn', 'quantity', 'available_copies', 'category')
    list_filter = ('category', 'created_at')
    search_fields = ('title', 'author', 'isbn')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'membership_date', 'is_active')
    list_filter = ('is_active', 'membership_date')
    search_fields = ('name', 'email', 'phone')
    readonly_fields = ('created_at', 'membership_date')


@admin.register(BorrowRecord)
class BorrowRecordAdmin(admin.ModelAdmin):
    list_display = ('get_member_name', 'get_book_title', 'borrow_date', 'due_date', 'is_returned', 'is_overdue')
    list_filter = ('is_returned', 'borrow_date', 'due_date')
    search_fields = ('member__name', 'book__title')
    readonly_fields = ('borrow_date',)
    
    def get_member_name(self, obj):
        return obj.member.name
    get_member_name.short_description = 'Member'
    
    def get_book_title(self, obj):
        return obj.book.title
    get_book_title.short_description = 'Book'
