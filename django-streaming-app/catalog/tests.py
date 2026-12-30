from django.test import TestCase
from .models import Movie, User


class CatalogTests(TestCase):
    def test_public_pages(self):
        for path in ["/", "/login/", "/register/"]:
            self.assertEqual(self.client.get(path).status_code, 200)
        self.assertEqual(self.client.get("/movies/").status_code, 302)

    def test_library(self):
        user = User.objects.create_user("reader")
        self.client.force_login(user)
        movie = Movie.objects.create(title="Signals", category="OTHER")
        for path in ["/movies/", "/search/?query=sign", f"/movies/{movie.pk}"]:
            self.assertContains(self.client.get(path), "Signals")
        self.assertTrue(user.watched.filter(pk=movie.pk).exists())
        self.assertEqual(self.client.get(f"/profile/{user.pk}").status_code, 200)
        other = User.objects.create_user("other")
        self.assertEqual(self.client.get(f"/profile/{other.pk}").status_code, 404)
        self.assertRedirects(self.client.post("/logout/"), "/")
