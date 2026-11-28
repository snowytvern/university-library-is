from datetime import timedelta

from django.utils import timezone
from rest_framework import viewsets, status, serializers
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from .models import User, Author, Genre, Publisher, Book, BookCopy, Reservation, Loan, Fine
from .permissions import IsLibrarianOrAdmin, IsAdminRole, IsOwnerOrStaff
from .serializers import (
    UserSerializer, RegisterSerializer, AuthorSerializer, GenreSerializer,
    PublisherSerializer, BookSerializer, BookCopySerializer,
    ReservationSerializer, LoanSerializer, FineSerializer,
    AdminUserCreateSerializer,  # <- ДОБАВИЛИ ИМПОРТ
)


class RegisterViewSet(viewsets.GenericViewSet):
    serializer_class = RegisterSerializer
    permission_classes = []

    def create(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by('id')
    permission_classes = [IsAdminRole]

    def get_serializer_class(self):
        if self.action == 'create':
            return AdminUserCreateSerializer
        return UserSerializer

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def me(self, request):
        return Response(self.get_serializer(request.user).data)


class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]


class GenreViewSet(viewsets.ModelViewSet):
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]


class PublisherViewSet(viewsets.ModelViewSet):
    queryset = Publisher.objects.all()
    serializer_class = PublisherSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.prefetch_related('authors', 'copies').all()
    serializer_class = BookSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    search_fields = ['title', 'authors__last_name', 'isbn']
    ordering_fields = ['title', 'year']


class BookCopyViewSet(viewsets.ModelViewSet):
    queryset = BookCopy.objects.select_related('book').all()
    serializer_class = BookCopySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    search_fields = ['inventory_number', 'book__title']
    filterset_fields = ['status', 'book']


class ReservationViewSet(viewsets.ModelViewSet):
    queryset = Reservation.objects.select_related('reader', 'copy', 'copy__book').all()
    serializer_class = ReservationSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrStaff]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role in ('librarian', 'admin'):
            return qs
        return qs.filter(reader=self.request.user)

    def perform_create(self, serializer):
        copy = serializer.validated_data['copy']
        if copy.status != BookCopy.STATUS_AVAILABLE:
            raise serializers.ValidationError({'copy': 'Экземпляр недоступен для бронирования.'})
        copy.status = BookCopy.STATUS_RESERVED
        copy.save()
        serializer.save(
            reader=self.request.user,
            expires_at=timezone.now() + timedelta(hours=24),
        )

    @action(detail=True, methods=['post'], permission_classes=[IsLibrarianOrAdmin])
    def confirm(self, request, pk=None):
        reservation = self.get_object()
        reservation.status = Reservation.STATUS_CONFIRMED
        reservation.save()
        return Response(self.get_serializer(reservation).data)

    @action(detail=True, methods=['post'], permission_classes=[IsLibrarianOrAdmin])
    def cancel(self, request, pk=None):
        reservation = self.get_object()
        reservation.status = Reservation.STATUS_CANCELLED
        reservation.copy.status = BookCopy.STATUS_AVAILABLE
        reservation.copy.save()
        reservation.save()
        return Response(self.get_serializer(reservation).data)


class LoanViewSet(viewsets.ModelViewSet):
    queryset = Loan.objects.select_related('reader', 'copy', 'copy__book').all()
    serializer_class = LoanSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.role in ('librarian', 'admin'):
            return qs
        return qs.filter(reader=self.request.user)

    @action(detail=False, methods=['post'], permission_classes=[IsLibrarianOrAdmin])
    def issue(self, request):
        copy_id = request.data.get('copy')
        reader_id = request.data.get('reader')
        days = int(request.data.get('days', 14))

        try:
            copy = BookCopy.objects.get(pk=copy_id)
            reader = User.objects.get(pk=reader_id)
        except (BookCopy.DoesNotExist, User.DoesNotExist):
            return Response({'detail': 'Экземпляр или читатель не найден.'}, status=404)

        if copy.status not in (BookCopy.STATUS_AVAILABLE, BookCopy.STATUS_RESERVED):
            return Response({'detail': 'Экземпляр недоступен.'}, status=400)

        loan = Loan.objects.create(
            copy=copy, reader=reader,
            due_at=timezone.now() + timedelta(days=days),
        )
        copy.status = BookCopy.STATUS_LOANED
        copy.save()

        Reservation.objects.filter(
            copy=copy,
            status__in=[Reservation.STATUS_PENDING, Reservation.STATUS_CONFIRMED]
        ).update(status=Reservation.STATUS_CANCELLED)

        return Response(LoanSerializer(loan).data, status=201)

    @action(detail=True, methods=['post'], permission_classes=[IsLibrarianOrAdmin])
    def return_book(self, request, pk=None):
        loan = self.get_object()
        if loan.status == Loan.STATUS_CLOSED:
            return Response({'detail': 'Выдача уже закрыта.'}, status=400)
        loan.returned_at = timezone.now()
        loan.status = Loan.STATUS_CLOSED
        loan.save()
        loan.copy.status = BookCopy.STATUS_AVAILABLE
        loan.copy.save()
        return Response(self.get_serializer(loan).data)


class FineViewSet(viewsets.ModelViewSet):
    queryset = Fine.objects.select_related('reader', 'loan').all()
    serializer_class = FineSerializer
    permission_classes = [IsLibrarianOrAdmin]