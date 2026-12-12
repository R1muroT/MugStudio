from django.db.models import Prefetch
from rest_framework import viewsets

from .models import MugTemplate, MugAngle
from .serializers import MugTemplateSerializer


class MugTemplateViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = MugTemplateSerializer

    queryset = (
        MugTemplate.objects
        .filter(is_active=True)
        .prefetch_related(
            Prefetch(
                "angles",
                queryset=MugAngle.objects.filter(is_active=True)
            )
        )
    )