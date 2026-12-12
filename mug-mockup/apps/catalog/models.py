
from django.db import models


class MugTemplate(models.Model):

    name = models.CharField(
        max_length=100,
        verbose_name="Nombre"
    )

    capacity_oz = models.PositiveSmallIntegerField(
        default=11,
        verbose_name="Capacidad en onzas"
    )

    description = models.TextField(
        blank=True
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        verbose_name = "Plantilla de taza"
        verbose_name_plural = "Plantillas de tazas"

    def __str__(self):
        return f"{self.name} ({self.capacity_oz} oz)"


class MugAngle(models.Model):

    class AngleType(models.TextChoices):
        FRONT = "front", "Frontal"
        LEFT = "left", "Asa izquierda"
        RIGHT = "right", "Asa derecha"
        TILTED = "tilted", "Inclinada"

    template = models.ForeignKey(
        MugTemplate,
        on_delete=models.CASCADE,
        related_name="angles"
    )

    name = models.CharField(
        max_length=100
    )

    angle_type = models.CharField(
        max_length=20,
        choices=AngleType.choices
    )

    base_image = models.ImageField(
        upload_to="templates/base/"
    )

    print_mask = models.ImageField(
        upload_to="templates/masks/"
    )

    lighting_map = models.ImageField(
        upload_to="templates/lighting/",
        blank=True,
        null=True
    )

    is_active = models.BooleanField(
        default=True
    )

    class Meta:
        verbose_name = "Ángulo de taza"
        verbose_name_plural = "Ángulos de tazas"

    def __str__(self):
        return f"{self.template.name} - {self.name}"
