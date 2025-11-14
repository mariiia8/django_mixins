from django.test import TestCase, Client
from django.urls import reverse
from .models import Movie
from .services import MediaFactory


class MovieModelTests(TestCase):
    def setUp(self):
        self.movie_data = {
            'title': 'Интерстеллар',
            'creator': 'Кристофер Нолан',
            'publication_date': '2014-11-07',
            'duration': 169,
            'format': 'MP4',
            'director': 'Кристофер Нолан',
        }
        self.movie = Movie.objects.create(**self.movie_data)

    def test_movie_creation(self):
        self.assertIsInstance(self.movie, Movie)
        self.assertEqual(self.movie.title, self.movie_data['title'])
        self.assertEqual(self.movie.director, self.movie_data['director'])

    def test_get_description(self):
        desc = self.movie.get_description()
        self.assertIn("Фильм", desc)
        self.assertIn(self.movie.title, desc)
        self.assertIn(self.movie.director, desc)

    def test_play_trailer(self):
        trailer = self.movie.play_trailer()
        self.assertIn(self.movie.title, trailer)
        self.assertIn("Воспроизведение трейлера", trailer)

    def test_polymorphic_behavior(self):
        media_item = MediaFactory.create_media('movie', **self.movie_data)
        self.assertIsInstance(media_item, Movie)
        self.assertEqual(media_item.title, self.movie_data['title'])


class MovieViewActionTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.movie_data = {
            'title': 'Начало',
            'creator': 'Кристофер Нолан',
            'publication_date': '2010-07-16',
            'duration': 148,
            'format': 'MP4',
            'director': 'Кристофер Нолан',
        }
        self.movie = Movie.objects.create(**self.movie_data)

    def test_describe_action(self):
        url = reverse('media_library:media_action', args=['movie', self.movie.id])
        response = self.client.post(url, {'action': 'describe'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(response.status_code, 200)
        self.assertIn("Фильм", response.json()['result'])

    def test_play_trailer_action(self):
        url = reverse('media_library:media_action', args=['movie', self.movie.id])
        response = self.client.post(url, {'action': 'play_trailer'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(response.status_code, 200)
        self.assertIn("Воспроизведение трейлера", response.json()['result'])

    def test_download_action(self):
        url = reverse('media_library:media_action', args=['movie', self.movie.id])
        response = self.client.post(url, {'action': 'download'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(response.status_code, 200)

        # Проверяем, что результат содержит любое из ожидаемых слов: "скачать", "скачивание", "download"
        result_text = response.json()['result'].lower()
        self.assertTrue(
            any(word in result_text for word in ["скачать", "скачивание", "download"]),
            msg=f"Unexpected download result: {result_text}"
        )
