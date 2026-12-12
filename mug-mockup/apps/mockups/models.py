
import uuid

from django.db import models
from apps.catalog.models import MugAngle
from pathlib import Path

def design_upload_path(instance, filename):
    extension = Path(filename).suffix.lower()

    allowed_extensions = {
        ".png",
        ".jpg",
        ".jpeg",
        ".webp",
    }

    if extension not in allowed_extensions:
        extension = ".png"

    return f"designs/{uuid.uuid4().hex}{extension}"


def result_upload_path(instance, filename):
    return f"results/{uuid.uuid4().hex}.png"


class MockupJob(models.Model):

    class Status(models.TextChoices):
        PENDING = "pending", "Pendiente"
        PROCESSING = "processing", "Procesando"
        COMPLETED = "completed", "Completado"
        FAILED = "failed", "Fallido"

    angle = models.ForeignKey(
        MugAngle,
        on_delete=models.PROTECT,
        related_name="mockup_jobs"
    )

    input_design = models.ImageField(
        upload_to=design_upload_path
    )

    output_image = models.ImageField(
        upload_to=result_upload_path,
        blank=True,
        null=True
    )

    parameters = models.JSONField(
        default=dict,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )

    error_message = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    completed_at = models.DateTimeField(
        blank=True,
        null=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Mockup #{self.pk} - {self.status}"
