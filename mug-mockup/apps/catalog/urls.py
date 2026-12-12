from rest_framework.routers import DefaultRouter
from .views import MugTemplateViewSet

router = DefaultRouter()

router.register(
    r"templates",
    MugTemplateViewSet,
    basename="mug-template"
)

urlpatterns = router.urls