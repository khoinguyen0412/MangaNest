from django.db import models
from django.contrib.auth.models import User
from django.conf import settings


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

class Manga(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    thumbnail = models.ImageField(upload_to="manga_thumbnails/", blank=True, null=True)
    tags = models.ManyToManyField(Tag, blank=True)

    view_count = models.PositiveIntegerField(default=0)
    bookmark_count = models.PositiveIntegerField(default=0)

    # auto-calculated ranking score
    popularity_score = models.FloatField(default=0)

    def update_popularity(self):
        # Adjust weight here (bookmark = 3x view)
        bookmark_weight = 3
        self.popularity_score = self.view_count + (bookmark_weight * self.bookmark_count)
        self.save(update_fields=["popularity_score"])  

    def __str__(self):
        return self.title


class Chapter(models.Model):
    manga = models.ForeignKey(Manga, on_delete=models.CASCADE, related_name="chapters")
    number = models.IntegerField()
    title = models.CharField(max_length=200, blank=True)
    updated_at = models.DateTimeField(auto_now=True) 

    class Meta:
        unique_together = ("manga", "number")
        ordering = ["number"]

    def __str__(self):
        return f"{self.manga.title} - Chapter {self.number}"


def page_upload_path(instance, filename):
    manga_title = instance.chapter.manga.title.replace(" ", "_").lower()
    return f"manga_pages/{manga_title}/chapter_{instance.chapter.number}/{filename}"


class Page(models.Model):
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name="pages")
    image = models.ImageField(upload_to=page_upload_path)
    page_number = models.IntegerField()

    class Meta:
        unique_together = ("chapter", "page_number")
        ordering = ["page_number"]

    def __str__(self):
        return f"{self.chapter} - Page {self.page_number}"
     
class Country(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

class Gender(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    age = models.PositiveIntegerField(null=True, blank=True)
    gender = models.ForeignKey(Gender, on_delete=models.SET_NULL, null=True, blank=True)
    country = models.ForeignKey(Country, on_delete=models.SET_NULL, null=True, blank=True)

    show_bookmarks = models.BooleanField(default=True)
    show_reading_history = models.BooleanField(default=True)

    def __str__(self):
        return self.user.username    


class Bookmark(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    manga = models.ForeignKey(Manga, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'manga')

    def __str__(self):
        return f"{self.user.username} bookmarked {self.manga.title}"
    

class Comment(models.Model):
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name="comments", null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='replies'
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} - Chapter {self.chapter.number}"
    

class CommentVote(models.Model):
    VOTE_CHOICES = (
        (1, 'Like'),
        (-1, 'Dislike'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name='votes')
    vote = models.SmallIntegerField(choices=VOTE_CHOICES)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'comment')  # One vote per user per comment
    
class ReadingHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reading_history')
    manga = models.ForeignKey('Manga', on_delete=models.CASCADE)
    chapter = models.ForeignKey('Chapter', on_delete=models.CASCADE)
    last_read = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-last_read']  # Most recent first
        unique_together = ('user', 'chapter')  # Optional: one entry per chapter per user
