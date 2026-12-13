"""URL routes for the ESG graph backend."""
from django.urls import path
from graph.views import FilterView, GraphView, NodeDetailView, SearchView

urlpatterns = [
    path("api/graph/", GraphView.as_view()),
    path("api/graph/node/<str:slug>/", NodeDetailView.as_view()),
    path("api/graph/search/", SearchView.as_view()),
    path("api/graph/filter/", FilterView.as_view()),
]
