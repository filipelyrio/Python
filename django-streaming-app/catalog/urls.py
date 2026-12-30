from django.contrib.auth import views as auth_view
from django.urls import path, reverse_lazy

from .views import Homepage, MovieDetail, MovieList, Profile, Register, Search

app_name = "catalog"

urlpatterns = [
    path("", Homepage.as_view(), name="homepage"),
    path("movies/", MovieList.as_view(), name="movies"),
    path("movies/<int:pk>", MovieDetail.as_view(), name="detail"),
    path("search/", Search.as_view(), name="search"),
    path(
        "login/", auth_view.LoginView.as_view(template_name="login.html"), name="login"
    ),
    path(
        "logout/",
        auth_view.LogoutView.as_view(next_page="catalog:homepage"),
        name="logout",
    ),
    path("profile/<int:pk>", Profile.as_view(), name="profile"),
    path("register/", Register.as_view(), name="register"),
    path(
        "password/",
        auth_view.PasswordChangeView.as_view(
            template_name="profile.html", success_url=reverse_lazy("catalog:movies")
        ),
        name="password",
    ),
]
