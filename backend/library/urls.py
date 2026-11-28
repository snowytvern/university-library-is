from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import (
    RegisterViewSet, UserViewSet, AuthorViewSet, GenreViewSet, PublisherViewSet,
    BookViewSet, BookCopyViewSet, ReservationViewSet, LoanViewSet, FineViewSet,
)

router = DefaultRouter()
router.register(r'register', RegisterViewSet, basename='register')
router.register(r'users', UserViewSet, basename='users')
router.register(r'authors', AuthorViewSet, basename='authors')
router.register(r'genres', GenreViewSet, basename='genres')
router.register(r'publishers', PublisherViewSet, basename='publishers')
router.register(r'books', BookViewSet, basename='books')
router.register(r'copies', BookCopyViewSet, basename='copies')
router.register(r'reservations', ReservationViewSet, basename='reservations')
router.register(r'loans', LoanViewSet, basename='loans')
router.register(r'fines', FineViewSet, basename='fines')

urlpatterns = [
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('', include(router.urls)),
]