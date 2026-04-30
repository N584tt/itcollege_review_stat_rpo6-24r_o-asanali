from django.contrib import admin
from .models import Place, Review


@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):
    list_display = ('name', 'address', 'avg_rating', 'review_count', 'fetched_at')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display  = ('author_name', 'rating', 'has_reply', 'likes_count', 'date_created')
    list_filter   = ('rating', 'has_reply')
    search_fields = ('author_name', 'text')
