from rest_framework import serializers

from .models import User, Author, Genre, Publisher, Book, BookCopy, Reservation, Loan, Fine


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'card_number']
        read_only_fields = ['role']


class AdminUserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'first_name', 'last_name', 'role', 'card_number']

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'first_name', 'last_name', 'card_number']

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ['id', 'first_name', 'last_name']


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ['id', 'name']


class PublisherSerializer(serializers.ModelSerializer):
    class Meta:
        model = Publisher
        fields = ['id', 'name']


class BookCopySerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source='book.title', read_only=True)

    class Meta:
        model = BookCopy
        fields = ['id', 'book', 'book_title', 'inventory_number', 'status', 'location']


class BookSerializer(serializers.ModelSerializer):
    authors = AuthorSerializer(many=True, read_only=True)
    author_ids = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Author.objects.all(), write_only=True, required=False
    )
    genre_name = serializers.CharField(source='genre.name', read_only=True)
    publisher_name = serializers.CharField(source='publisher.name', read_only=True)
    copies = BookCopySerializer(many=True, read_only=True)
    available_count = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = [
            'id', 'title', 'authors', 'author_ids', 'genre', 'genre_name',
            'publisher', 'publisher_name', 'isbn', 'year', 'annotation',
            'copies', 'available_count',
        ]

    def get_available_count(self, obj):
        return obj.copies.filter(status=BookCopy.STATUS_AVAILABLE).count()

    def create(self, validated_data):
        author_ids = validated_data.pop('author_ids', [])
        book = Book.objects.create(**validated_data)
        book.authors.set(author_ids)
        return book

    def update(self, instance, validated_data):
        author_ids = validated_data.pop('author_ids', None)
        instance = super().update(instance, validated_data)
        if author_ids is not None:
            instance.authors.set(author_ids)
        return instance


class ReservationSerializer(serializers.ModelSerializer):
    reader_username = serializers.CharField(source='reader.username', read_only=True)
    copy_inventory = serializers.CharField(source='copy.inventory_number', read_only=True)
    book_title = serializers.CharField(source='copy.book.title', read_only=True)

    class Meta:
        model = Reservation
        fields = [
            'id', 'reader', 'reader_username', 'copy', 'copy_inventory',
            'book_title', 'created_at', 'expires_at', 'status',
        ]
        read_only_fields = ['reader', 'created_at', 'status']


class LoanSerializer(serializers.ModelSerializer):
    reader_username = serializers.CharField(source='reader.username', read_only=True)
    copy_inventory = serializers.CharField(source='copy.inventory_number', read_only=True)
    book_title = serializers.CharField(source='copy.book.title', read_only=True)

    class Meta:
        model = Loan
        fields = [
            'id', 'copy', 'copy_inventory', 'book_title', 'reader', 'reader_username',
            'issued_at', 'due_at', 'returned_at', 'status',
        ]
        read_only_fields = ['issued_at', 'returned_at', 'status']


class FineSerializer(serializers.ModelSerializer):
    reader_username = serializers.CharField(source='reader.username', read_only=True)

    class Meta:
        model = Fine
        fields = ['id', 'loan', 'reader', 'reader_username', 'amount', 'reason', 'status', 'created_at']
        read_only_fields = ['created_at']