import logging

from io import BytesIO

from PIL import Image

from django.core.files.base import ContentFile
from django.utils import timezone

from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import AllowAny

from .models import MockupJob
from .serializers import (
    MockupJobSerializer,
    MockupGenerateSerializer
)

from .services.renderer import render_mockup


logger = logging.getLogger(__name__)


class MockupJobViewSet(viewsets.ReadOnlyModelViewSet):

    serializer_class = MockupJobSerializer

    queryset = (
        MockupJob.objects
        .select_related(
            "angle",
            "angle__template"
        )
        .all()
    )


def load_image(field, mode):

    with field.open("rb") as file:

        with Image.open(file) as image:

            return image.convert(mode)


class MockupGenerateView(APIView):

    parser_classes = [
        MultiPartParser,
        FormParser
    ]

    # Solo para pruebas locales.
    # Antes de publicar el sistema, configura autenticación.
    permission_classes = [AllowAny]

    def post(self, request):

        serializer = MockupGenerateSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data

        parameters = {
            "scale": data["scale"],
            "position_x": data["position_x"],
            "position_y": data["position_y"],
            "rotation": data["rotation"],
            "curvature": data["curvature"],
        }

        # 1. Crear el trabajo.
        job = MockupJob.objects.create(
            angle=data["angle"],
            input_design=data["design"],
            parameters=parameters
        )

        job.status = MockupJob.Status.PROCESSING
        job.save(update_fields=["status"])

        try:

            angle = job.angle

            # 2. Abrir las imágenes.
            design = load_image(
                job.input_design,
                "RGBA"
            )

            base_image = load_image(
                angle.base_image,
                "RGB"
            )

            mask = load_image(
                angle.print_mask,
                "L"
            )

            lighting_map = None

            if angle.lighting_map:
                lighting_map = load_image(
                    angle.lighting_map,
                    "L"
                )

            # 3. Ejecutar el motor de generación.
            result = render_mockup(
                design=design,
                base_image=base_image,
                mask=mask,
                lighting_map=lighting_map,
                scale=data["scale"],
                position_x=data["position_x"],
                position_y=data["position_y"],
                rotation=data["rotation"],
                curvature=data["curvature"]
            )

            # 4. Convertir el resultado en PNG.
            buffer = BytesIO()

            result.save(
                buffer,
                format="PNG",
                optimize=True
            )

            # 5. Guardar el resultado.
            job.output_image.save(
                f"mockup-{job.pk}.png",
                ContentFile(buffer.getvalue()),
                save=False
            )

            job.status = MockupJob.Status.COMPLETED
            job.completed_at = timezone.now()
            job.save()

            return Response(
                MockupJobSerializer(
                    job,
                    context={"request": request}
                ).data,
                status=status.HTTP_201_CREATED
            )

        except Exception:

            logger.exception(
                "Error generando el mockup %s",
                job.pk
            )

            job.status = MockupJob.Status.FAILED

            job.error_message = (
                "No fue posible generar el mockup. "
                "Revisa la plantilla y sus imágenes."
            )

            job.completed_at = timezone.now()

            job.save(
                update_fields=[
                    "status",
                    "error_message",
                    "completed_at"
                ]
            )

            return Response(
                {
                    "id": job.pk,
                    "status": job.status,
                    "detail": job.error_message
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )