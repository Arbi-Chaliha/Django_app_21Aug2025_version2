from django.urls import path, include
from . import views
from . import api_views

app_name = 'troubleshooter_app'

urlpatterns = [
    # UI Views
    path('', views.troubleshooter_view, name='troubleshooter'),
    path('results/', views.troubleshooter_results_view, name='troubleshooter_results'),
    path('api/serial_numbers/', api_views.get_serial_numbers_api, name='api_serial_numbers'),
    path('api/job_numbers/<str:serial_number>/', api_views.get_job_numbers_api, name='api_job_numbers'),
    path('api/job_starts/<str:serial_number>/<str:job_number>/', api_views.get_job_starts_api, name='api_job_starts'),
    path('api/partition_id/<str:serial_number>/<str:job_number>/<str:job_start>/', api_views.get_partition_id_api, name='api_partition_id'),
    path('api/', include('troubleshooter_app.api_urls')),
]
