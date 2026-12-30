from .models import Movie


def recent_movies(request):
    movies = Movie.objects.all().order_by("-created_at")[:8]
    if movies:
        featured_movie = movies[0]
    else:
        featured_movie = None
    return {"recent_movies": movies, "featured_movie": featured_movie}


def popular_movies(request):
    movies = Movie.objects.all().order_by("-views")[:8]
    return {"popular_movies": movies}
