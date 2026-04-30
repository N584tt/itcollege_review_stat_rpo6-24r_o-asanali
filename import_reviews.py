"""
import_reviews.py — переносит данные из reviews.db (скрапер) в Django БД

Запускать из папки Django-проекта (рядом с manage.py):
    python import_reviews.py

Путь к reviews.db можно изменить через переменную REVIEWS_DB_PATH.
"""

import os
import sys
import sqlite3
import django

# ── Настройка Django ──────────────────────────────────────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'otzyv.settings')
django.setup()

from otzyv_app.models import Place, Review

# ── Путь к файлу скрапера ─────────────────────────────────
# Измените на свой путь если reviews.db лежит в другой папке
REVIEWS_DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'reviews.db')


def import_data():
    if not os.path.exists(REVIEWS_DB_PATH):
        print(f'❌ Файл не найден: {REVIEWS_DB_PATH}')
        print('   Укажите правильный путь в переменной REVIEWS_DB_PATH')
        sys.exit(1)

    src = sqlite3.connect(REVIEWS_DB_PATH)
    src.row_factory = sqlite3.Row

    # ── Импорт заведений ──────────────────────────────────
    places = src.execute('SELECT * FROM places').fetchall()
    print(f'Заведений в источнике: {len(places)}')
    for p in places:
        Place.objects.update_or_create(
            id=p['id'],
            defaults={
                'name':         p['name'],
                'address':      p['address'] or '',
                'category':     p['category'] or '',
                'avg_rating':   p['avg_rating'],
                'review_count': p['review_count'] or 0,
            }
        )
    print(f'✅ Заведений сохранено: {len(places)}')

    # ── Импорт отзывов ────────────────────────────────────
    reviews = src.execute('SELECT * FROM reviews').fetchall()
    print(f'Отзывов в источнике: {len(reviews)}')

    new_count = 0
    for r in reviews:
        _, created = Review.objects.get_or_create(
            id=r['id'],
            defaults={
                'place_id':     r['place_id'],
                'rating':       r['rating'],
                'rating_label': r['rating_label'] or '',
                'text':         r['text'] or '',
                'author_name':  r['author_name'] or 'Аноним',
                'author_url':   r['author_url'] or '',
                'date_created': r['date_created'] or '',
                'likes_count':  r['likes_count'] or 0,
                'has_reply':    bool(r['has_reply']),
                'reply_text':   r['reply_text'] or '',
            }
        )
        if created:
            new_count += 1

    src.close()
    print(f'✅ Отзывов новых: {new_count}, уже было: {len(reviews) - new_count}')
    print(f'\n📊 Итого в Django БД:')
    print(f'   Place:  {Place.objects.count()}')
    print(f'   Review: {Review.objects.count()}')


if __name__ == '__main__':
    import_data()
