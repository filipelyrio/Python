from django.shortcuts import redirect, reverse
from .models import Movie, User
from .forms import RegistrationForm, HomeForm
from django.views.generic import ListView, DetailView, FormView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin


# Create your views here.


class Homepage(FormView):
    template_name = "homepage.html"
    form_class = HomeForm

    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("catalog:movies")
        else:
            return super().get(request, *args, **kwargs)

    def get_success_url(self):
        email = self.request.POST.get("email")
        users = User.objects.filter(email=email)
        if users:
            return reverse("catalog:login")
        else:
            return reverse("catalog:register")


class MovieList(LoginRequiredMixin, ListView):
    template_name = "movies.html"
    model = Movie


class Search(LoginRequiredMixin, ListView):
    template_name = "search.html"
    model = Movie

    def get_queryset(self):
        query = self.request.GET.get("query")
        if query:
            object_list = self.model.objects.filter(title__icontains=query)
            return object_list
        else:
            return self.model.objects.none()


class MovieDetail(LoginRequiredMixin, DetailView):
    template_name = "detail.html"
    model = Movie

    def get(self, request, *args, **kwargs):
        movie = self.get_object()
        movie.views += 1
        movie.save()
        user = request.user
        user.watched.add(movie)
        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super(MovieDetail, self).get_context_data(**kwargs)
        related_movies = self.model.objects.filter(
            category=self.object.category
        ).exclude(pk=self.object.pk)[:3]
        context["related_movies"] = related_movies
        return context


class Profile(LoginRequiredMixin, UpdateView):
    template_name = "profile.html"
    model = User

    def get_queryset(self):
        return User.objects.filter(pk=self.request.user.pk)

    fields = ["first_name", "last_name", "email"]

    def get_success_url(self):
        return reverse("catalog:movies")


class Register(FormView):
    template_name = "register.html"
    form_class = RegistrationForm

    def form_valid(self, form):
        form.save()
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("catalog:login")
