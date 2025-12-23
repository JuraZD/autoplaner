from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views, api_views

app_name = "planer"

# Django REST Framework router
router = DefaultRouter()
router.register(r"osobe", api_views.OsobaViewSet, basename="osoba")
router.register(r"vozila", api_views.VoziloViewSet, basename="vozilo")
router.register(r"plan", api_views.PlanViewSet, basename="plan")
router.register(r"dnevnik", api_views.DnevnikPromjenaViewSet, basename="dnevnik")
router.register(r"praznici", api_views.PraznikViewSet, basename="praznik")

urlpatterns = [
    # Frontend views
    path("", views.kalendar_view, name="kalendar"),
    path("dnevnik/", views.dnevnik_view, name="dnevnik_view"),
    # REST API endpoints
    path("api/", include(router.urls)),
    path(
        "api/provijeri-koliziju/",
        api_views.provijeri_koliziju,
        name="provijeri_koliziju",
    ),
    # FullCalendar endpoint (poseban format)
    path(
        "api/planovi/",
        api_views.PlanViewSet.as_view({"get": "calendar"}),
        name="plan_calendar",
    ),
]
