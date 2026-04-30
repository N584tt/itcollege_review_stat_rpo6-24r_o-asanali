from django.db import models


class Place(models.Model):
    """Заведение (колледж/организация) из 2GIS."""
    id            = models.CharField(max_length=50, primary_key=True, verbose_name='ID 2GIS')
    name          = models.CharField(max_length=255, verbose_name='Название')
    address       = models.CharField(max_length=500, blank=True, verbose_name='Адрес')
    category      = models.CharField(max_length=255, blank=True, verbose_name='Категория')
    avg_rating    = models.FloatField(null=True, blank=True, verbose_name='Средний рейтинг')
    review_count  = models.IntegerField(default=0, verbose_name='Кол-во отзывов')
    fetched_at    = models.DateTimeField(auto_now=True, verbose_name='Обновлено')

    class Meta:
        db_table            = 'otzyv_app_place'
        verbose_name        = 'Заведение'
        verbose_name_plural = 'Заведения'

    def __str__(self):
        return self.name


class Review(models.Model):
    """Отзыв из 2GIS."""
    RATING_CHOICES = [(i, f'{i} ★') for i in range(1, 6)]

    id            = models.CharField(max_length=50, primary_key=True, verbose_name='ID отзыва')
    place         = models.ForeignKey(Place, on_delete=models.CASCADE,related_name='reviews', verbose_name='Заведение')
    rating        = models.IntegerField(null=True, blank=True, choices=RATING_CHOICES,verbose_name='Оценка')
    rating_label  = models.CharField(max_length=100, blank=True, verbose_name='Метка оценки')
    text          = models.TextField(blank=True, verbose_name='Текст отзыва')
    author_name   = models.CharField(max_length=255, blank=True, verbose_name='Автор')
    author_url    = models.URLField(blank=True, verbose_name='Профиль автора')
    date_created  = models.CharField(max_length=50, blank=True, verbose_name='Дата отзыва')
    likes_count   = models.IntegerField(default=0, verbose_name='Лайки')
    has_reply     = models.BooleanField(default=False, verbose_name='Есть ответ')
    reply_text    = models.TextField(blank=True, verbose_name='Ответ заведения')
    scraped_at    = models.DateTimeField(auto_now_add=True, verbose_name='Спарсен')

    class Meta:
        db_table            = 'otzyv_app_review'
        verbose_name        = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering            = ['-scraped_at']

    def __str__(self):
        return f'{self.author_name} — {self.rating}★ ({self.place.name})'
