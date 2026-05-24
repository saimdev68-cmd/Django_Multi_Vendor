from django.urls import path
from . import views

app_name = "review"

urlpatterns = [
    path("<int:pk>/update/",views.ReviewUpdateView.as_view(),name="review_update"),
    path("<int:pk>/delete/",views.ReviewDeleteView.as_view(),name="review_delete"),
]
