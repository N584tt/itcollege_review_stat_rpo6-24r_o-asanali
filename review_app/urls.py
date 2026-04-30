from django.urls import path
from . import views

app_name = 'review'

urlpatterns = [
    path('',         views.dashboard_view,    name='dashboard'),
    path('reviews/', views.review_list_view,  name='review_list'),
]
