from rest_framework import serializers
from .models import MockupJob


class MockupJobSerializer(serializers.ModelSerializer):
    angle_name = serializers.CharField(
        source="angle.name",
        read_only=True
    )

    template_name = serializers.CharField(
        source="angle.template.name",
        read_only=True
    )

    class Meta:
        model = MockupJob
        fields = [
            "id",
            "angle",
            "angle_name",
            "template_name",
            "input_design",
            "output_image",
            "parameters",
            "status",
            "error_message",
            "created_at",
            "completed_at",
        ]
        read_only_fields = [
            "id",
            "output_image",
            "status",
            "error_message",
            "created_at",
            "completed_at",
        ]

from PIL import Image, UnidentifiedImageError

from rest_framework import serializers

from apps.catalog.models import MugAngle
from .models import MockupJob


class MockupGenerateSerializer(serializers.Serializer):

    angle = serializers.PrimaryKeyRelatedField(
        queryset=MugAngle.objects.filter(
            is_active=True,
            template__is_active=True
        )
    )

    design = serializers.ImageField()

    scale = serializers.FloatField(
        required=False,
        default=1.0,
        min_value=0.1,
        max_value=3.0
    )

    position_x = serializers.IntegerField(
        required=False,
        default=0,
        min_value=-6000,
        max_value=6000
    )

    position_y = serializers.IntegerField(
        required=False,
        default=0,
        min_value=-6000,
        max_value=6000
    )

    rotation = serializers.FloatField(
        required=False,
        default=0,
        min_value=-180,
        max_value=180
    )

    curvature = serializers.FloatField(
        required=False,
        default=0.65,
        min_value=0,
        max_value=1
    )

    def validate_design(self, value):

        max_size = 10 * 1024 * 1024

        if value.size > max_size:
            raise serializers.ValidationError(
                "El diseño no puede superar los 10 MB."
            )

        try:
            value.seek(0)

            with Image.open(value) as image:

                image_format = image.format
                width, height = image.size
                frames = getattr(image, "n_frames", 1)

                if image_format not in {"PNG", "JPEG", "WEBP"}:
                    raise serializers.ValidationError(
                        "Formato no permitido. Usa PNG, JPG o WEBP."
                    )

                if not (
                    256 <= width <= 6000
                    and 256 <= height <= 6000
                ):
                    raise serializers.ValidationError(
                        "Las dimensiones deben estar entre 256 y 6000 píxeles."
                    )

                if frames > 1:
                    raise serializers.ValidationError(
                        "No se permiten imágenes animadas."
                    )

                image.verify()

        except (
            UnidentifiedImageError,
            OSError,
            ValueError,
            Image.DecompressionBombError
        ):
            raise serializers.ValidationError(
                "El archivo no es una imagen válida."
            )

        finally:
            value.seek(0)

        return value