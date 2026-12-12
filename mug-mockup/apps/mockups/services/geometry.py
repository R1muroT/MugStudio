
import numpy as np

from PIL import Image


def cylindrical_warp(image, curvature=0.65):
    """
    Deforma una imagen para simular una superficie cilíndrica.

    curvature:
        0.0 = sin deformación.
        0.65 = curvatura moderada.
        1.0 = curvatura pronunciada.
    """

    if not 0 <= curvature <= 1:
        raise ValueError("La curvatura debe estar entre 0 y 1.")

    if curvature == 0:
        return image.copy()

    image = image.convert("RGBA")

    width, height = image.size

    source = np.asarray(
        image,
        dtype=np.float32
    )

    # Coordenadas horizontales normalizadas: -1 a 1.
    x = np.linspace(-1, 1, width)

    # Ángulo máximo de proyección.
    max_angle = curvature * (np.pi / 3)

    # Inversión de la proyección cilíndrica.
    angles = np.arcsin(
        x * np.sin(max_angle)
    )

    source_x = (
        (angles / max_angle + 1) / 2
    ) * (width - 1)

    # Coordenadas verticales.
    source_y = np.arange(height)

    map_x, map_y = np.meshgrid(
        source_x,
        source_y
    )

    x0 = np.floor(map_x).astype(np.int32)
    y0 = map_y.astype(np.int32)

    x1 = np.minimum(x0 + 1, width - 1)
    y1 = np.minimum(y0 + 1, height - 1)

    dx = (map_x - x0)[..., None]
    dy = (map_y - y0)[..., None]

    # Interpolación bilineal.
    top = (
        source[y0, x0] * (1 - dx)
        + source[y0, x1] * dx
    )

    bottom = (
        source[y1, x0] * (1 - dx)
        + source[y1, x1] * dx
    )

    result = (
        top * (1 - dy)
        + bottom * dy
    )

    result = np.clip(
        result,
        0,
        255
    ).astype(np.uint8)

    return Image.fromarray(
        result,
        mode="RGBA"
    )
