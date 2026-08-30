from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path("create/", views.create_poll, name="create_poll"),
    path("<int:question_id>/", views.detail, name="detail"),
    path("<int:question_id>/vote/", views.vote, name="vote"),
    path("<int:question_id>/results/", views.results, name="results"),
    path("search/", views.search_polls, name="search_polls"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
]