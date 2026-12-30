from django.db import models
from django.utils import timezone
from django.contrib.auth.models import AbstractUser

# Create your models here.


CATEGORIES = (
    ("ANALYSIS", "Analysis"),
    ("PROGRAMMING", "Programming"),
    ("PRESENTATION", "Presentation"),
    ("OTHER", "Other"),
)


class Movie(models.Model):
    title = models.CharField(max_length=100)
    thumb = models.ImageField(upload_to="thumb_movies")
    description = models.TextField(max_length=10000)
    category = models.CharField(max_length=15, choices=CATEGORIES)
    views = models.IntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.title


class Episode(models.Model):
    movie = models.ForeignKey(
        "Movie", related_name="episodes", on_delete=models.CASCADE
    )
    title = models.CharField(max_length=100)
    video = models.URLField()

    def __str__(self):
        return self.movie.title + " / " + self.title


class User(AbstractUser):
    watched = models.ManyToManyField("Movie")
