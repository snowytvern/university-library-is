from django.contrib.auth.models import AbstractUser, Group, Permission
from django.core.validators import MinValueValidator
from django.db import models


class User(AbstractUser):
    ROLE_READER = 'reader'
    ROLE_LIBRARIAN = 'librarian'
    ROLE_ADMIN = 'admin'
    ROLE_CHOICES = [
        (ROLE_READER, 'Читатель'),
        (ROLE_LIBRARIAN, 'Библиотекарь'),
        (ROLE_ADMIN, 'Администратор'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_READER)
    card_number = models.CharField(max_length=20, blank=True)

    # Переопределяем M2M-поля с уникальным related_name, чтобы не конфликтовать с auth.User
    groups = models.ManyToManyField(
        Group,
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name='library_user_set',
        related_query_name='library_user',
    )
    user_permissions = models.ManyToManyField(
        Permission,
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name='library_user_set',
        related_query_name='library_user',
    )

    def __str__(self):
        return f'{self.get_full_name() or self.username} ({self.get_role_display()})'


class Author(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f'{self.last_name} {self.first_name}'.strip()


class Genre(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Publisher(models.Model):
    name = models.CharField(max_length=150, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField(max_length=255)
    authors = models.ManyToManyField(Author, related_name='books', blank=True)
    genre = models.ForeignKey(Genre, on_delete=models.SET_NULL, null=True, blank=True, related_name='books')
    publisher = models.ForeignKey(Publisher, on_delete=models.SET_NULL, null=True, blank=True, related_name='books')
    isbn = models.CharField(max_length=20, blank=True)
    year = models.PositiveIntegerField(null=True, blank=True)
    annotation = models.TextField(blank=True)

    class Meta:
        ordering = ['title']

    def __str__(self):
        return self.title


class BookCopy(models.Model):
    STATUS_AVAILABLE = 'available'
    STATUS_RESERVED = 'reserved'
    STATUS_LOANED = 'loaned'
    STATUS_WRITTEN_OFF = 'written_off'
    STATUS_CHOICES = [
        (STATUS_AVAILABLE, 'Доступен'),
        (STATUS_RESERVED, 'Забронирован'),
        (STATUS_LOANED, 'Выдан'),
        (STATUS_WRITTEN_OFF, 'Списан'),
    ]
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='copies')
    inventory_number = models.CharField(max_length=30, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_AVAILABLE)
    location = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ['book__title', 'inventory_number']

    def __str__(self):
        return f'{self.book.title} [{self.inventory_number}]'


class Reservation(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_CONFIRMED = 'confirmed'
    STATUS_CANCELLED = 'cancelled'
    STATUS_EXPIRED = 'expired'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Ожидает'),
        (STATUS_CONFIRMED, 'Подтверждена'),
        (STATUS_CANCELLED, 'Отменена'),
        (STATUS_EXPIRED, 'Истекла'),
    ]
    reader = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reservations')
    copy = models.ForeignKey(BookCopy, on_delete=models.CASCADE, related_name='reservations')
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Бронь {self.reader.username} → {self.copy.inventory_number} ({self.status})'


class Loan(models.Model):
    STATUS_ACTIVE = 'active'
    STATUS_CLOSED = 'closed'
    STATUS_OVERDUE = 'overdue'
    STATUS_CHOICES = [
        (STATUS_ACTIVE, 'Активна'),
        (STATUS_CLOSED, 'Закрыта'),
        (STATUS_OVERDUE, 'Просрочена'),
    ]
    copy = models.ForeignKey(BookCopy, on_delete=models.CASCADE, related_name='loans')
    reader = models.ForeignKey(User, on_delete=models.CASCADE, related_name='loans')
    issued_at = models.DateTimeField(auto_now_add=True)
    due_at = models.DateTimeField()
    returned_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE)

    class Meta:
        ordering = ['-issued_at']

    def __str__(self):
        return f'Выдача {self.copy.inventory_number} → {self.reader.username}'


class Fine(models.Model):
    STATUS_OPEN = 'open'
    STATUS_PAID = 'paid'
    STATUS_CHOICES = [
        (STATUS_OPEN, 'Открыта'),
        (STATUS_PAID, 'Погашена'),
    ]
    loan = models.OneToOneField(Loan, on_delete=models.CASCADE, related_name='fine')
    reader = models.ForeignKey(User, on_delete=models.CASCADE, related_name='fines')
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    reason = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_OPEN)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Задолженность {self.reader.username}: {self.amount}'