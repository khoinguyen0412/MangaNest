from rest_framework import serializers
from django.contrib.auth.models import User
from .models import *
import logging
logger = logging.getLogger(__name__)


class UserProfileSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)
    gender_name = serializers.CharField(source='gender.name', read_only=True)
    country_name = serializers.CharField(source='country.name', read_only=True)

    class Meta:
        model = UserProfile
        fields = ['user', 'age', 'gender', 'gender_name', 'country', 'country_name']

class UserSerializer(serializers.ModelSerializer):
    userprofile = UserProfileSerializer(required=False)
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'userprofile', 'password']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password= validated_data['password'],
        )

        # If nested userprofile data exists, create it
        userprofile_data = validated_data.get('userprofile')
        if userprofile_data:
            UserProfile.objects.create(
                user=user,
                age=userprofile_data.get('age'),
                gender=userprofile_data.get('gender'),
                country=userprofile_data.get('country')
            )
        else:
            # Optional: create empty profile
            UserProfile.objects.create(user=user)

        return user

   

    def update(self, instance, validated_data):
        # Pop nested userprofile data if exists
        profile_data = validated_data.pop('userprofile', None)
        # password = validated_data.pop('password', None)
        
        # Update User fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if profile_data:
            profile, created = UserProfile.objects.get_or_create(user=instance)
            for attr, value in profile_data.items():
                setattr(profile, attr, value)
            profile.save()

        return instance
    

class CountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ['id', 'name']


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['name']

class ChapterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chapter
        fields = ["id", "number", "title", "updated_at", "pages"]

class MangaSerializer(serializers.ModelSerializer):
    thumbnail_url = serializers.SerializerMethodField()
    tags = TagSerializer(many=True, read_only=True)
    chapters = ChapterSerializer(many=True, read_only=True)

    class Meta:
        model = Manga
        fields = ['id', 'title', 'author', 'description', 'thumbnail_url', 'tags',"chapters","view_count","bookmark_count","popularity_score"]

    def get_thumbnail_url(self, obj):
        request = self.context.get('request')
        if obj.thumbnail and hasattr(obj.thumbnail, 'url'):
            return request.build_absolute_uri(obj.thumbnail.url)
        return None

class PageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Page
        fields = ["id", "page_number", "image_url"]

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image and hasattr(obj.image, 'url'):
            return request.build_absolute_uri(obj.image.url)
        return None
    
class ChapterDetailSerializer(serializers.ModelSerializer):
    pages = PageSerializer(many=True, read_only=True)

    class Meta:
        model = Chapter
        fields = ["id", "number", "title", "updated_at", "pages"]

class ReadingHistorySerializer(serializers.ModelSerializer):
    manga_title = serializers.CharField(source='manga.title', read_only=True)
    chapter_title = serializers.CharField(source='chapter.title', read_only=True)
    chapter_number = serializers.CharField(source='chapter.number', read_only=True)
    manga_thumbnail = serializers.ImageField(source='manga.thumbnail', read_only=True) # Add this

    class Meta:
        model = ReadingHistory
        fields = ['id', 'manga', 'manga_title', 'manga_thumbnail',"chapter_number", 'chapter', 'chapter_title', 'last_read']
        read_only_fields = ['id', 'user', 'last_read']


class BookmarkSerializer(serializers.ModelSerializer):
    manga_title = serializers.CharField(source='manga.title', read_only=True)
    manga_thumbnail = serializers.ImageField(source='manga.thumbnail', read_only=True)  # add this

    class Meta:
        model = Bookmark
        fields = ['id', 'manga', 'manga_title', 'manga_thumbnail', 'user', 'created_at']
        read_only_fields = ['user', 'created_at']
  


class CommentSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    likes_count = serializers.SerializerMethodField(read_only=True)
    dislikes_count = serializers.SerializerMethodField(read_only=True)
    replies_count = serializers.SerializerMethodField(read_only=True)
    # replies = serializers.SerializerMethodField()
    class Meta:
        model = Comment
        fields = ['id', 'chapter', 'user','username', 'content', 'created_at', 'updated_at', 'likes_count', 'dislikes_count','parent','replies_count']
        read_only_fields = ['user', 'updated_at']

    def get_likes_count(self, obj):
        return obj.votes.filter(vote=1).count()
    def get_dislikes_count(self, obj):
        return obj.votes.filter(vote=-1).count()
    
    def get_replies_count(self, obj):
        # Count the number of direct replies (children) for this comment
        return obj.replies.count()
    
    def get_replies(self, obj):
        """
        Load replies only if include_replies=true was passed.
        Otherwise return an empty list (to keep API lightweight).
        """
        request = self.context.get('request')

        include_replies = (
            request and request.query_params.get('include_replies') == 'true'
        )

        if include_replies:
            # Recursive loading
            queryset = obj.replies.all().order_by("created_at")
            return CommentSerializer(
                queryset,
                many=True,
                context=self.context
            ).data

        return []
    
    

class CommentVoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = CommentVote
        fields = ['id', 'comment', 'vote']
        read_only_fields = ['id']


