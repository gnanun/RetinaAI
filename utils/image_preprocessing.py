from __future__ import annotations

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter


def _rgb_image(image: Image.Image) -> Image.Image:
    if not isinstance(image, Image.Image):
        raise ValueError("A decoded image is required.")
    return image.convert("RGB").copy()


def resize_image(
    image: Image.Image,
    size: tuple[int, int] = (224, 224),
    preserve_aspect_ratio: bool = True,
) -> Image.Image:
    source = _rgb_image(image)
    target_width, target_height = size
    if target_width <= 0 or target_height <= 0:
        raise ValueError("Target image dimensions must be positive.")

    resampling = getattr(Image, "Resampling", Image).LANCZOS
    if not preserve_aspect_ratio:
        return source.resize(size, resampling)

    source.thumbnail(size, resampling)
    canvas = Image.new("RGB", size, (0, 0, 0))
    offset = ((target_width - source.width) // 2, (target_height - source.height) // 2)
    canvas.paste(source, offset)
    return canvas


def normalize_image(image: Image.Image | np.ndarray) -> np.ndarray:
    array = np.asarray(image, dtype=np.float32)
    if array.ndim not in (2, 3) or not np.isfinite(array).all():
        raise ValueError("Image must be a finite grayscale or color array.")
    if array.size and (array.min() < 0 or array.max() > 255):
        raise ValueError("Image pixel values must be in the range 0–255.")
    return array / 255.0


def denoise_image(image: Image.Image, strength: float = 0.15) -> Image.Image:
    if not 0 <= strength <= 1:
        raise ValueError("Denoising strength must be between 0 and 1.")
    source = _rgb_image(image)
    if strength == 0:
        return source.copy()
    filtered = source.filter(ImageFilter.MedianFilter(size=3))
    return Image.blend(source, filtered, strength)


def improve_contrast(image: Image.Image, factor: float = 1.1) -> Image.Image:
    if factor <= 0:
        raise ValueError("Contrast factor must be positive.")
    return ImageEnhance.Contrast(_rgb_image(image)).enhance(factor)


def enhance_illumination(
    image: Image.Image,
    target_brightness: float = 128.0,
    max_adjustment: float = 1.25,
) -> Image.Image:
    if target_brightness <= 0 or max_adjustment < 1:
        raise ValueError("Illumination adjustment parameters are invalid.")
    source = _rgb_image(image)
    current = float(np.asarray(source.convert("L"), dtype=np.float32).mean())
    if current == 0:
        return source.copy()
    factor = min(max(target_brightness / current, 1 / max_adjustment), max_adjustment)
    return ImageEnhance.Brightness(source).enhance(factor)


def enhance_retina(image: Image.Image) -> Image.Image:
    source = _rgb_image(image)
    illuminated = enhance_illumination(source)
    return improve_contrast(illuminated, factor=1.1)


def preprocess_image(
    image: Image.Image,
    size: tuple[int, int] = (224, 224),
    normalize: bool = False,
    enhance: bool = False,
) -> np.ndarray:
    source = enhance_retina(image) if enhance else _rgb_image(image)
    resized = resize_image(source, size=size)
    array = np.asarray(resized, dtype=np.float32)
    return array / 255.0 if normalize else array
