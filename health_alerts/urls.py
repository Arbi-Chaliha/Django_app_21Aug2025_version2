from django.urls import path
from . import views  # Import views for function-based view `index`
from .views import TeradataViewListView,SpecificTeradataView  # Import the class-based view

urlpatterns = [
    path('', TeradataViewListView.as_view(), name='teradata_view_list'),
    path('<str:view_name>/', SpecificTeradataView.as_view(), name='specific_teradata_view'),
]