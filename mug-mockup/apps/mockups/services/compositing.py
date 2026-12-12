
from PIL import Image


from PIL import Image


def prepare_design(
    design,
    mask,
    scale=1.0,
    position_x=0,
    position_y=0,
    rotation=0
):
    design = design.convert("RGBA")
    mask = mask.convert("L")

    canvas_width, canvas_height = mask.size

    bbox = mask.getbbox()

    if bbox is None:
        raise ValueError(
            "La máscara no contiene un área imprimible."
        )

    left, top, right, bottom = bbox

    area_width = right - left
    area_height = bottom - top

    if area_width <= 0 or area_height <= 0:
        raise ValueError("Área imprimible inválida.")

    design_ratio = design.width / design.height
    area_ratio = area_width / area_height

    # Ajustar el diseño conservando su proporción.
    if design_ratio > area_ratio:
        new_width = area_width
        new_height = round(area_width / design_ratio)
    else:
        new_height = area_height
        new_width = round(area_height * design_ratio)

    new_width = max(1, round(new_width * scale))
    new_height = max(1, round(new_height * scale))

    design = design.resize(
        (new_width, new_height),
        Image.Resampling.LANCZOS
    )

    design = design.rotate(
        rotation,
        resample=Image.Resampling.BICUBIC,
        expand=False
    )

    canvas = Image.new(
        "RGBA",
        (canvas_width, canvas_height),
        (0, 0, 0, 0)
    )

    center_x = (left + right) // 2 + position_x
    center_y = (top + bottom) // 2 + position_y

    paste_x = center_x - design.width // 2
    paste_y = center_y - design.height // 2

    # Calcular la zona visible del diseño.
    dest_left = max(0, paste_x)
    dest_top = max(0, paste_y)

    dest_right = min(
        canvas_width,
        paste_x + design.width
    )

    dest_bottom = min(
        canvas_height,
        paste_y + design.height
    )

    if dest_left >= dest_right or dest_top >= dest_bottom:
        raise ValueError(
            "El diseño quedó completamente fuera del lienzo."
        )

    # Calcular qué parte del diseño debemos recortar.
    source_left = dest_left - paste_x
    source_top = dest_top - paste_y

    source_right = source_left + (dest_right - dest_left)
    source_bottom = source_top + (dest_bottom - dest_top)

    visible_design = design.crop(
        (
            source_left,
            source_top,
            source_right,
            source_bottom
        )
    )

    canvas.alpha_composite(
        visible_design,
        dest=(dest_left, dest_top)
    )

    return canvas



import numpy as np


def composite_mug(
    base_image,
    design_layer,
    mask,
    lighting_map=None
):
    """
    Combina el diseño con la fotografía original.
    """

    base = base_image.convert("RGB")
    design = design_layer.convert("RGBA")
    mask = mask.convert("L")

    if not (
        base.size == design.size == mask.size
    ):
        raise ValueError(
            "Las imágenes deben tener las mismas dimensiones."
        )

    design_rgb = np.asarray(
        design.convert("RGB"),
        dtype=np.float32
    )

    design_alpha = np.asarray(
        design.getchannel("A"),
        dtype=np.float32
    ) / 255.0

    base_rgb = np.asarray(
        base,
        dtype=np.float32
    )

    mask_array = np.asarray(
        mask,
        dtype=np.float32
    ) / 255.0

    # Iluminación neutra cuando no existe mapa.
    if lighting_map is not None:

        light = lighting_map.convert("L")

        if light.size != base.size:
            raise ValueError(
                "El mapa de iluminación debe coincidir "
                "con las dimensiones de la taza."
            )

        light_array = np.asarray(
            light,
            dtype=np.float32
        )

        # 128 representa iluminación neutra.
        factor = light_array / 128.0

        factor = np.clip(
            factor,
            0.45,
            1.65
        )[..., None]

        design_rgb = np.clip(
            design_rgb * factor,
            0,
            255
        )

    # Máscara + transparencia del diseño.
    alpha = (
        mask_array * design_alpha
    )[..., None]

    # Composición sobre la fotografía original.
    result = (
        design_rgb * alpha
        + base_rgb * (1 - alpha)
    )

    result = np.clip(
        result,
        0,
        255
    ).astype(np.uint8)

    return Image.fromarray(
        result,
        mode="RGB"
    )
