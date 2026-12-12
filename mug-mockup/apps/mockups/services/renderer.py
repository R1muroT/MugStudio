
from PIL import Image

from .geometry import cylindrical_warp

from .compositing import (
    prepare_design,
    composite_mug
)


def render_mockup(
    design,
    base_image,
    mask,
    lighting_map=None,
    scale=1.0,
    position_x=0,
    position_y=0,
    rotation=0,
    curvature=0.65
):
    """
    Genera un mockup de taza de manera síncrona.
    """

    base = base_image.convert("RGB")
    mask = mask.convert("L")

    if base.size != mask.size:
        raise ValueError(
            "La fotografía y la máscara deben tener "
            "las mismas dimensiones."
        )

    if lighting_map is not None:
        if lighting_map.size != base.size:
            raise ValueError(
                "La iluminación debe tener las mismas "
                "dimensiones que la fotografía."
            )

    if not 0.1 <= scale <= 3:
        raise ValueError("Escala fuera de rango.")

    if not -180 <= rotation <= 180:
        raise ValueError("Rotación fuera de rango.")

    # 1. Ajustar diseño.
    design_layer = prepare_design(
        design=design,
        mask=mask,
        scale=scale,
        position_x=position_x,
        position_y=position_y,
        rotation=rotation
    )

    # 2. Aplicar curvatura.
    curved_design = cylindrical_warp(
        design_layer,
        curvature=curvature
    )

    # 3. Combinar iluminación y máscara.
    result = composite_mug(
        base_image=base,
        design_layer=curved_design,
        mask=mask,
        lighting_map=lighting_map
    )

    return result
