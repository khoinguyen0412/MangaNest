from django.contrib.auth.models import User
from rest_framework import viewsets
from .serializers import *
from django.contrib.auth import authenticate
# from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status,generics
from rest_framework.views import APIView
from django.contrib.auth.hashers import make_password
from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAdminUser
from rest_framework import viewsets, permissions,filters
from rest_framework.decorators import action
from django.core.cache import cache
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission: read-only for everyone, write only for owner.
    """

    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to anyone
        if request.method in permissions.SAFE_METHODS:
            return True

        # Write permissions only to the owner
        return obj.user == request.user

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

class BookmarkViewSet(viewsets.ModelViewSet):
    serializer_class = BookmarkSerializer

    def get_queryset(self):
        user_id = self.request.query_params.get("user")

        # Default to current user if no ?user= provided
        if not user_id:
            return Bookmark.objects.filter(user=self.request.user)

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Bookmark.objects.none()

        profile = user.userprofile
        viewer = self.request.user

        if viewer != user and not profile.show_bookmarks:
            return Bookmark.objects.none()

        return Bookmark.objects.filter(user=user)
       
    def perform_create(self, serializer):
        bookmark = serializer.save(user=self.request.user)

        # --- Increment manga bookmark count ---
        manga = bookmark.manga
        manga.bookmark_count = manga.bookmark_count + 1
        manga.save(update_fields=["bookmark_count"])
        manga.update_popularity()

    
    def perform_destroy(self, instance):
        manga = instance.manga

        # Delete the bookmark
        instance.delete()

        # Decrease count but never go below 0
        if manga.bookmark_count > 0:
            manga.bookmark_count -= 1

        manga.save(update_fields=["bookmark_count"])
        manga.update_popularity()




class RegisterUserView(APIView):
    permission_classes = []  # Allow any user to hit this endpoint

    def post(self, request):
        username = request.data.get('username')
        email = request.data.get('email')
        password = request.data.get('password')

        if User.objects.filter(username=username).exists():
            return Response({'error': 'Username already exists'}, status=status.HTTP_400_BAD_REQUEST)
        if User.objects.filter(email=email).exists():
            return Response({'error': 'Email already exists'}, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.create(
            username=username,
            email=email,
            password=make_password(password)
        )
        return Response({'message': 'User created successfully'}, status=status.HTTP_201_CREATED)

class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        if not email or not password:
            return Response({"message": "Please provide both email and password."},
                            status=status.HTTP_400_BAD_REQUEST)

        try:
            # Find user by email
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"message": "Invalid email or password."},
                            status=status.HTTP_401_UNAUTHORIZED)

        # Authenticate using username behind the scenes
        user = authenticate(username=user.username, password=password)

        if user is not None:
            token, created = Token.objects.get_or_create(user=user)
            return Response({
                "message": "Login successful!",
                "token": token.key,
                "username": user.username,
                "user_id": user.id,
                "is_admin":user.is_superuser,
                "email": user.email
            }, status=status.HTTP_200_OK)
        else:
            return Response({"message": "Invalid email or password."},
                            status=status.HTTP_401_UNAUTHORIZED)
        

class AdminLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        try:
            user_obj = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({'error': 'Invalid email or password'}, status=status.HTTP_400_BAD_REQUEST)

        user = authenticate(username=user_obj.username, password=password)

        if user is not None:
            if user.is_staff or user.is_superuser:
                # Only now create/get token
                token, created = Token.objects.get_or_create(user=user)
                return Response({
                    'message': 'Admin login successful',
                    'username': user.username,
                    'token': token.key,
                    'is_admin': True
                })
            else:
                return Response({'error': 'Access denied: not an admin'}, status=status.HTTP_403_FORBIDDEN)
        else:
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_400_BAD_REQUEST)

class TagViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]
    queryset = Tag.objects.all()
    serializer_class = TagSerializer

class CountryListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    queryset = Country.objects.all()
    serializer_class = CountrySerializer
    tags = serializers.PrimaryKeyRelatedField(queryset=Tag.objects.all(), many=True)

class UserListView(generics.ListAPIView):
    # Only normal users, exclude superuser and staff
    queryset = User.objects.filter(is_superuser=False, is_staff=False).order_by('id')
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser]

class UserDetailView(generics.RetrieveUpdateAPIView):
    permission_classes = [AllowAny]
    queryset = User.objects.all()
    serializer_class = UserSerializer
    # permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        username = self.kwargs.get('username')
        target_user = User.objects.get(username=username)

        # Admins can access/edit any user
        if self.request.user.is_staff or self.request.user.is_superuser:
            return target_user

        # Normal users can only edit their own profile
        if target_user == self.request.user:
            return target_user

        # Others can view the profile but not update
        if self.request.method in ['GET', 'HEAD', 'OPTIONS']:
            return target_user

        # Deny update for other users
        self.permission_denied(self.request, message="Not allowed to edit this user.")

class AdminCreateUserView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminUser]

class UserDeleteView(generics.DestroyAPIView):
    queryset = User.objects.all()
    permission_classes = [IsAdminUser]

    def destroy(self, request, *args, **kwargs):
        user = self.get_object()
        username = user.username
        self.perform_destroy(user)
        return Response(
            {"message": f"User '{username}' and their profile have been deleted."},
            status=status.HTTP_200_OK
        )
    
class MangaViewSet(viewsets.ModelViewSet):
    permission_classes = [AllowAny]
    queryset = Manga.objects.all()
    serializer_class = MangaSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    search_fields = ['title']
    filterset_fields = ['tags__name'] 

    def get_queryset(self):
        """
        Order manga by popularity score (highest first).
        """
        return Manga.objects.all().order_by('-popularity_score', '-view_count')

    def get_serializer(self, *args, **kwargs):
        """
        Use a different serializer for list vs retrieve.
        """
        if self.action == 'list':
            # For list view, exclude chapters
            class MangaListSerializer(MangaSerializer):
                class Meta(MangaSerializer.Meta):
                    fields = ['id', 'title', 'author', 'description', 'thumbnail_url', 'tags',"view_count","bookmark_count","popularity_score"]
            kwargs['context'] = self.get_serializer_context()
            return MangaListSerializer(*args, **kwargs)

        # For retrieve (detail), include chapters
        return super().get_serializer(*args, **kwargs)
    
    @action(detail=False, methods=['get'])
    def recommendations(self, request):
        user = request.user
        logger.info(user)

        if not user.is_authenticated:
            recommended = Manga.objects.all().order_by('-popularity_score')[:4]
        else:
            read_manga_ids = ReadingHistory.objects.filter(user=user).values_list('manga_id', flat=True)
            logger.info("Read manga IDs:", list(read_manga_ids))
            if read_manga_ids:
                # Get tags of mangas the user has read
                user_tags = Tag.objects.filter(manga__in=read_manga_ids).distinct()

                # Recommend mangas sharing those tags excluding mangas user already read
                recommended = (
                    Manga.objects.filter(tags__in=user_tags)
                    .exclude(id__in=read_manga_ids)
                    .distinct()
                    .order_by('-popularity_score')[:3]
                )

                # If no recommendations found, fallback to top popular
                if not recommended.exists():
                    recommended = Manga.objects.all().order_by('-popularity_score')[:3]

            else:
                recommended = Manga.objects.all().order_by('-popularity_score')[:3]

        serializer = self.get_serializer(recommended, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[])
    def add_view(self, request, pk=None):
        """
        Count one view for a manga.
        Works for logged-in AND guest users.
        Used when a user opens a chapter.
        """
        try:
            manga = Manga.objects.get(id=pk)
        except Manga.DoesNotExist:
            return Response({"error": "Manga not found"}, status=404)

        # ---- RATE LIMITING (1 view per user/IP per manga every 2 minutes) ----
        identifier = None

        if request.user.is_authenticated:
            identifier = f"user_{request.user.id}"
        else:
            # Fallback to IP-based identifier for guest users
            identifier = request.META.get("REMOTE_ADDR", "unknown_ip")

        cache_key = f"manga_view_{pk}_{identifier}"
        last_viewed = cache.get(cache_key)

        if last_viewed:
            return Response({"message": "View already counted recently"}, status=200)

        # Count the view
        manga.view_count = manga.view_count + 1
        manga.save()
        manga.update_popularity()

        # Save rate limit for 2 minutes
        cache.set(cache_key, True, timeout=120)

        return Response({"message": "View counted"}, status=200)



class ChapterViewSet(viewsets.ModelViewSet):
    queryset = Chapter.objects.all()
    serializer_class = ChapterSerializer


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all().order_by('-created_at')
    serializer_class = CommentSerializer

    def get_permissions(self):
        # Anyone can read, only logged-in can write/edit/delete
        if self.action in ['list', 'retrieve']:
            permission_classes = [permissions.AllowAny]
        else:
            permission_classes = [permissions.IsAuthenticated]
        return [permission() for permission in permission_classes]

    def get_queryset(self):
        queryset = Comment.objects.all()

        # Only filter during LIST requests
        if self.action == "list":
            chapter_id = self.request.query_params.get("chapter")
            parent_id = self.request.query_params.get("parent")

            if chapter_id:
                queryset = queryset.filter(chapter_id=chapter_id)

            if parent_id:
                queryset = queryset.filter(parent_id=parent_id)
            else:
                queryset = queryset.filter(parent__isnull=True)

        return queryset.order_by("-created_at")
    

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class ChapterDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    queryset = Chapter.objects.all()
    serializer_class = ChapterDetailSerializer

class ReadingHistoryViewSet(viewsets.ModelViewSet):
    serializer_class = ReadingHistorySerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        user_id = self.request.query_params.get('user')
        if user_id:
            return ReadingHistory.objects.filter(user_id=user_id).order_by('-last_read')
        if self.request.user.is_authenticated:
            return ReadingHistory.objects.filter(user=self.request.user).order_by('-last_read')
        return ReadingHistory.objects.none()
    
    @action(detail=False, methods=['get'])
    def latest(self, request):
        username = request.query_params.get("username")

        if username:
            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                return Response({"error": "User not found"}, status=404)
        else:
            # fallback: current user (must be authenticated)
            user = request.user
            if not user.is_authenticated:
                return Response({"error": "Authentication required"}, status=401)

        history = (
            ReadingHistory.objects
            .filter(user=user)
            .order_by('-last_read')[:3]
        )

        serializer = self.get_serializer(history, many=True)
        return Response(serializer.data, status=200)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    # ✅ Custom endpoint for marking a chapter as read
    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def mark_read(self, request):
        user = request.user
        manga_id = request.data.get('manga')
        chapter_id = request.data.get('chapter')

        if not manga_id or not chapter_id:
            return Response({'error': 'Missing manga or chapter ID'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            manga = Manga.objects.get(id=manga_id)
            chapter = Chapter.objects.get(id=chapter_id)
        except (Manga.DoesNotExist, Chapter.DoesNotExist):
            return Response({'error': 'Invalid manga or chapter ID'}, status=status.HTTP_404_NOT_FOUND)

        # ✅ Use the actual field name from your model
        history, created = ReadingHistory.objects.update_or_create(
            user=user,
            manga=manga,
            defaults={'chapter': chapter}
        )

        serializer = self.get_serializer(history)
        return Response(serializer.data, status=status.HTTP_200_OK)


class CommentVoteViewSet(viewsets.ModelViewSet):
    serializer_class = CommentVoteSerializer
    permission_classes = [permissions.IsAuthenticated]

    # def perform_create(self, serializer):
    #     logger.info("Creating CommentVote")
    #     serializer.save(user=self.request.user)

    @action(detail=False, methods=['post'])
    def vote(self, request):
        user = self.request.user
        comment_id = request.data.get('comment')
        value = request.data.get('value')

        if value not in [1, -1]:
            return Response({'error': 'Invalid vote value'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            comment = Comment.objects.get(id=comment_id)
        except Comment.DoesNotExist:
            return Response({'error': 'Comment not found'}, status=status.HTTP_404_NOT_FOUND)

        existing_vote = CommentVote.objects.filter(user=user, comment=comment).first()

        if existing_vote:
            if existing_vote.vote == value:
                existing_vote.delete()
            else:
                existing_vote.vote = value
                existing_vote.save()
                try:
                    print("Vote updated successfully")
                except Exception as e:
                    print(f"Error saving vote update: {e}")
                    return Response({'error': 'Failed to update vote'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            CommentVote.objects.create(user=user, comment=comment, vote=value)
        
        serializer = CommentSerializer(comment) 

        return Response({
            'message': 'Vote processed',
            'likes_count': serializer.data["likes_count"],
            'dislikes_count': serializer.data["dislikes_count"],
            'comment': serializer.data,
        }, status=status.HTTP_200_OK)