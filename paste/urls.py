from django.urls import path
from .views import PasteListCreateView, PasteDetailView, MyPasteListView, UnlockPasteView

urlpatterns = [
    path('pastes/', PasteListCreateView.as_view(), name='paste-list'),
    path('pastes/my-pastes/', MyPasteListView.as_view(), name='my-pastes'),
    path('pastes/<slug:slug>/', PasteDetailView.as_view(), name='paste-detail'),
    path('pastes/<slug:slug>/unlock/', UnlockPasteView.as_view(), name='paste-unlock'),
]