import json
from django.shortcuts import render
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.db.models import Count, Avg, Q
from .models import Place, Review


# ═══════════════════════════════════════════════════════════
#  ДАШБОРД — главная аналитика отзывов
# ═══════════════════════════════════════════════════════════

def dashboard_view(request):
    place_id = '70000001040563276'  # Инновационный технический колледж

    try:
        place = Place.objects.get(id=place_id)
    except Place.DoesNotExist:
        place = None

    reviews_qs = Review.objects.filter(place_id=place_id)

    # ── 1. Распределение рейтингов (столбчатая диаграмма) ─────────────
    rating_data = (
        reviews_qs
        .filter(rating__isnull=False)
        .values('rating')
        .annotate(count=Count('id'))
        .order_by('rating')
    )
    rating_labels = [f'{r["rating"]} ★' for r in rating_data]
    rating_counts = [r['count'] for r in rating_data]
    rating_colors = {
        1: '#dc3545',   # красный
        2: '#fd7e14',   # оранжевый
        3: '#ffc107',   # жёлтый
        4: '#20c997',   # зелёный светлый
        5: '#198754',   # зелёный
    }
    rating_bg = [rating_colors.get(r['rating'], '#6c757d') for r in rating_data]

    # ── 2. Положительные vs Отрицательные (doughnut) ──────────────────
    positive = reviews_qs.filter(rating__gte=4).count()
    neutral  = reviews_qs.filter(rating=3).count()
    negative = reviews_qs.filter(rating__lte=2).count()

    # ── 3. С ответом vs Без ответа ─────────────────────────────────────
    with_reply    = reviews_qs.filter(has_reply=True).count()
    without_reply = reviews_qs.filter(has_reply=False).count()

    # ── 4. Отзывы с текстом vs только оценка ──────────────────────────
    with_text    = reviews_qs.exclude(text='').count()
    without_text = reviews_qs.filter(text='').count()

    # ── 5. Сводные числа ──────────────────────────────────────────────
    total         = reviews_qs.count()
    avg_rating    = reviews_qs.filter(rating__isnull=False).aggregate(a=Avg('rating'))['a']
    five_star     = reviews_qs.filter(rating=5).count()
    one_star      = reviews_qs.filter(rating=1).count()

    # ── 6. Топ-5 самых длинных отзывов ───────────────────────────────
    top_reviews = (
        reviews_qs
        .exclude(text='')
        .order_by('-likes_count', '-rating')[:5]
    )

    context = {
        'place':                   place,
        # графики
        'rating_labels_json':      json.dumps(rating_labels),
        'rating_counts_json':      json.dumps(rating_counts),
        'rating_bg_json':          json.dumps(rating_bg),
        'sentiment_counts_json':   json.dumps([positive, neutral, negative]),
        'reply_counts_json':       json.dumps([with_reply, without_reply]),
        'text_counts_json':        json.dumps([with_text, without_text]),
        # числа для карточек
        'total':                   total,
        'avg_rating':              round(avg_rating, 2) if avg_rating else '—',
        'five_star':               five_star,
        'one_star':                one_star,
        'positive':                positive,
        'negative':                negative,
        'with_reply':              with_reply,
        'reply_percent':           round(with_reply / total * 100, 1) if total else 0,
        # топ отзывы
        'top_reviews':             top_reviews,
    }
    return render(request, 'dashboard.html', context)


# ═══════════════════════════════════════════════════════════
#  СПИСОК ОТЗЫВОВ с фильтрами
# ═══════════════════════════════════════════════════════════

def review_list_view(request):
    qs = Review.objects.filter(place_id='70000001040563276').order_by('-scraped_at')

    # Фильтры
    rating_filter = request.GET.get('rating', '')
    reply_filter  = request.GET.get('has_reply', '')
    search        = request.GET.get('q', '').strip()

    if rating_filter:
        qs = qs.filter(rating=rating_filter)
    if reply_filter == '1':
        qs = qs.filter(has_reply=True)
    elif reply_filter == '0':
        qs = qs.filter(has_reply=False)
    if search:
        qs = qs.filter(Q(text__icontains=search) | Q(author_name__icontains=search))

    # AJAX
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        data = []
        for r in qs[:50]:
            data.append({
                'id':           r.id,
                'author_name':  r.author_name,
                'rating':       r.rating,
                'text':         r.text[:200],
                'has_reply':    r.has_reply,
                'date_created': r.date_created,
                'likes_count':  r.likes_count,
            })
        return JsonResponse({'reviews': data})

    paginator = Paginator(qs, 20)
    page_obj  = paginator.get_page(request.GET.get('page', 1))

    context = {
        'page_obj':      page_obj,
        'rating_filter': rating_filter,
        'reply_filter':  reply_filter,
        'search':        search,
        'total':         qs.count(),
    }
    return render(request, 'review_list.html', context)
