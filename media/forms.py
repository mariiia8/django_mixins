from django import forms
from .models import Book, AudioBook, Movie
from .services import MediaFactory

MEDIA_CHOICES = [
    ('book', 'Книга'),
    ('movie', 'Фильм'),
    ('audiobook', 'Аудиокнига'),
]

class MediaForm(forms.Form):
    media_type = forms.ChoiceField(choices=MEDIA_CHOICES, label="Тип медиа")
    title = forms.CharField(max_length=200)
    creator = forms.CharField(max_length=100, label="Автор/Режиссер")
    publication_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    
    # Книги
    isbn = forms.CharField(max_length=20, required=False)
    page_count = forms.IntegerField(required=False, min_value=1)
    
    # Фильмы
    duration = forms.IntegerField(required=False, min_value=1, label="Длительность (минуты)")
    format = forms.CharField(max_length=10, required=False)
    director = forms.CharField(max_length=100, required=False)
    
    # Аудиокниги
    narrator = forms.CharField(max_length=100, required=False)

    def clean(self):
        cleaned_data = super().clean()
        media_type = cleaned_data.get('media_type')
        
        if media_type == 'book':
            if not cleaned_data.get('isbn'):
                self.add_error('isbn', 'ISBN обязателен')
            if not cleaned_data.get('page_count'):
                self.add_error('page_count', 'Количество страниц обязательно')
        elif media_type == 'movie':
            if not cleaned_data.get('duration'):
                self.add_error('duration', 'Длительность обязательна для фильмов')
            if not cleaned_data.get('format'):
                self.add_error('format', 'Формат обязателен для фильмов')
            if not cleaned_data.get('director'):
                self.add_error('director', 'Режиссер обязателен для фильмов')
        elif media_type == 'audiobook':
            if not cleaned_data.get('duration'):
                self.add_error('duration', 'Длительность обязательна')
            if not cleaned_data.get('narrator'):
                self.add_error('narrator', 'Чтец обязателен')
        return cleaned_data

    def save(self):
        media_type = self.cleaned_data['media_type']
        media_data = {
            'title': self.cleaned_data['title'],
            'creator': self.cleaned_data['creator'],
            'publication_date': self.cleaned_data['publication_date'],
        }
        if media_type == 'book':
            media_data.update({
                'isbn': self.cleaned_data['isbn'],
                'page_count': self.cleaned_data['page_count'],
            })
        elif media_type == 'movie':
            media_data.update({
                'duration': self.cleaned_data['duration'],
                'format': self.cleaned_data['format'],
                'director': self.cleaned_data['director'],
            })
        elif media_type == 'audiobook':
            media_data.update({
                'duration': self.cleaned_data['duration'],
                'narrator': self.cleaned_data['narrator'],
            })
        return MediaFactory.create_media(media_type, **media_data)
