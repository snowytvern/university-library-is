from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta

from library.models import User, Author, Genre, Publisher, Book, BookCopy, Loan, Reservation


class Command(BaseCommand):
    help = 'Заполняет базу данных демонстрационными данными'

    def handle(self, *args, **kwargs):
        self.stdout.write('Очистка старых данных...')
        User.objects.exclude(is_superuser=True).delete()
        Book.objects.all().delete()
        Author.objects.all().delete()
        Genre.objects.all().delete()
        Publisher.objects.all().delete()

        self.stdout.write('Создание пользователей...')
        # Админ (если еще нет)
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123', role='admin')

        # Библиотекарь
        librarian = User.objects.create_user(
            username='librarian', password='lib123',
            first_name='Мария', last_name='Иванова', role='librarian'
        )
        # Читатели
        reader = User.objects.create_user(
            username='reader', password='reader123',
            first_name='Иван', last_name='Петров', role='reader', card_number='ЧБ-001'
        )

        self.stdout.write('Создание справочников...')
        genre1 = Genre.objects.create(name='Художественная литература')
        genre2 = Genre.objects.create(name='Программирование')
        genre3 = Genre.objects.create(name='История')

        pub1 = Publisher.objects.create(name='Эксмо')
        pub2 = Publisher.objects.create(name='Питер')
        pub3 = Publisher.objects.create(name='Наука')

        author1 = Author.objects.create(first_name='Лев', last_name='Толстой')
        author2 = Author.objects.create(first_name='Фёдор', last_name='Достоевский')
        author3 = Author.objects.create(first_name='Роберт', last_name='Мартин')

        self.stdout.write('Создание книг...')
        b1 = Book.objects.create(
            title='Война и мир', genre=genre1, publisher=pub1,
            year=1869, isbn='978-5-04-116000-1', annotation='Роман-эпопея.'
        )
        b1.authors.add(author1)

        b2 = Book.objects.create(
            title='Преступление и наказание', genre=genre1, publisher=pub1,
            year=1866, isbn='978-5-04-118000-1', annotation='Психологический роман.'
        )
        b2.authors.add(author2)

        b3 = Book.objects.create(
            title='Чистый код', genre=genre2, publisher=pub2,
            year=2008, isbn='978-5-4461-0960-9', annotation='Создание, анализ и рефакторинг.'
        )
        b3.authors.add(author3)

        self.stdout.write('Создание экземпляров...')
        c1 = BookCopy.objects.create(book=b1, inventory_number='INV-001', location='Зал 1, стеллаж 3')
        c2 = BookCopy.objects.create(book=b1, inventory_number='INV-002', location='Зал 1, стеллаж 3')
        c3 = BookCopy.objects.create(book=b2, inventory_number='INV-003', location='Зал 1, стеллаж 4')
        c4 = BookCopy.objects.create(book=b3, inventory_number='INV-004', location='Зал 2, стеллаж 1')

        self.stdout.write('Создание активных выдач...')
        # Один экземпляр выдан читателю
        c2.status = 'loaned'
        c2.save()
        Loan.objects.create(
            copy=c2, reader=reader,
            due_at=timezone.now() + timedelta(days=10),
            status='active'
        )

        self.stdout.write(self.style.SUCCESS('База данных успешно заполнена!'))
        self.stdout.write('Пользователи для входа:')
        self.stdout.write('  admin / admin123 (Администратор)')
        self.stdout.write('  librarian / lib123 (Библиотекарь)')
        self.stdout.write('  reader / reader123 (Читатель)')