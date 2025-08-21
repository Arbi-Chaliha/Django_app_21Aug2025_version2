import logging
from django.views import View
from django.http import JsonResponse
from django.shortcuts import render
from .database import TeradataDatabase  # Import the TeradataDatabase class
from teradatasql import OperationalError

logger = logging.getLogger(__name__)

# Initialize a single database instance for reuse
teradata_db = TeradataDatabase(
    host="20.234.253.191",
    user="wportal",
    password="oiurgflnjk987453OIUERT?!__.",
    # database="PRD_RP2APM_PRODUCT_VIEW",
    database="PRD_RP_WEBPORT_PRODUCT_VIEW",
)

class TeradataViewListView(View):
    """
    View to list all available Teradata views.
    Supports both JSON and HTML responses.
    """

    def get(self, request):
        try:
            print(teradata_db.database)
            data = teradata_db.fetch_views()  # Fetch available views
        except OperationalError as e:
            logger.error(f"Connection error: {e}", exc_info=True)
            return JsonResponse({'error': str(e)}, status=500)
        except Exception as e:
            logger.error(f"An unexpected error occurred: {e}", exc_info=True)
            return JsonResponse({'error': 'An unexpected error occurred'}, status=500)

        if request.headers.get('Accept') == 'application/json':
            return JsonResponse(data, safe=False)

        return render(request, 'health_alerts/teradata_view_list.html', {'data': data})


class SpecificTeradataView(View):
    """
    View to fetch data from a specific Teradata view.
    Supports both JSON and HTML responses.
    """

    def get(self, request, view_name):
        try:
            data = teradata_db.fetch_view_data(view_name)  # Fetch data for the specific view
        except Exception as e:
            logger.error(f"Error fetching Teradata view '{view_name}': {str(e)}", exc_info=True)
            return JsonResponse({'error': 'Database connection failed'}, status=500)

        if request.headers.get('Accept') == 'application/json':
            return JsonResponse(data, safe=False)

        return render(request, 'health_alerts/specific_teradata_view.html', {'data': data, 'view_name': view_name})