from django.urls import path, include

from rest_framework.routers import DefaultRouter

from .views import (
    MockupJobViewSet,
    MockupGenerateView
)


router = DefaultRouter()

router.register(
    r"jobs",
    MockupJobViewSet,
    basename="mockup-job"
)


urlpatterns = [

    path(
        "generate/",
        MockupGenerateView.as_view(),
        name="mockup-generate"
    ),

    path(
        "",
        include(router.urls)
    ),

]