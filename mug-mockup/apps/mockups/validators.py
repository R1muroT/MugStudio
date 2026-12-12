
from PIL import Image, UnidentifiedImageError


MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_FORMATS = {
    "PNG",
    "JPEG",
    "WEBP"
}

MIN_DIMENSION = 256
MAX_DIMENSION = 6000


def validate_design_image(file):

    if file.size > MAX_FILE_SIZE:
        raise ValueError(
            "El archivo no puede superar los 10 MB."
        )

    try:
        file.seek(0)

        with Image.open(file) as image:

            if image.format not in ALLOWED_FORMATS:
                raise ValueError(
                    "Formato permitido: PNG, JPG y WEBP."
                )

            width, height = image.size

            if (
                width < MIN_DIMENSION
                or height < MIN_DIMENSION
            ):
                raise ValueError(
                    "La imagen debe tener al menos "
                    "256 x 256 píxeles."
                )

            if (
                width > MAX_DIMENSION
                or height > MAX_DIMENSION
            ):
                raise ValueError(
                    "La imagen no puede superar "
                    "6000 x 6000 píxeles."
                )

            image.verify()

        file.seek(0)

    except (UnidentifiedImageError, OSError):
        raise ValueError(
            "El archivo enviado no es una imagen válida."
        )

    finally:
        file.seek(0)
