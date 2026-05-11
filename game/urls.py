from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("api/state/", views.game_state, name="game_state"),
    path("api/action/", views.game_action, name="game_action"),
    path("api/restart/", views.restart_game, name="restart_game"),
]
