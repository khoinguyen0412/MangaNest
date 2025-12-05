from django.urls import path, include
from rest_framework import routers
from .views import *

router = routers.DefaultRouter()
router.register(r'manga', MangaViewSet, basename='manga')
router.register(r'comments', CommentViewSet, basename='comments')
router.register(r'bookmarks', BookmarkViewSet, basename='bookmark')
router.register(r'reading-history', ReadingHistoryViewSet, basename='reading-history')
router.register(r'tags', TagViewSet)
router.register(r'comment-votes', CommentVoteViewSet, basename='comment-votes')

urlpatterns = [
    path('signup/', RegisterUserView.as_view(), name='signup'),
    path('login/', LoginView.as_view(), name='login'),
    path('user/<str:username>/', UserDetailView.as_view(), name='user-detail'),
    path('countries/', CountryListView.as_view(), name='country-list'),


    ################# Admin URLs #################
    path('staff/users/', UserListView.as_view(), name='admin-user-list'),
    path('staff/login/', AdminLoginView.as_view(), name='admin-login'),
    path('staff/create-user/', AdminCreateUserView.as_view(), name='admin-create-user'),
    path('staff/user/<int:pk>/delete', UserDeleteView.as_view(), name='admin-user-delete'),


    path("chapters/<int:pk>/", ChapterDetailView.as_view(), name="chapter-detail"),
    

    path('', include(router.urls)),
]


