from __future__ import annotations

import html
import io
import os
from typing import Any, Callable

import numpy as np
from PIL import Image, UnidentifiedImageError


SUPPORTED_FORMATS = {
    ".jpg": "JPEG",
    ".jpeg": "JPEG",
    ".png": "PNG",
}
MAX_FILE_BYTES = 20 * 1024 * 1024
MIN_IMAGE_DIMENSION = 224
MAX_IMAGE_PIXELS = 40_000_000


def validate_file(
    file: Any,
    filename: str | None = None,
    max_bytes: int = MAX_FILE_BYTES,
) -> bytes:
    """Read and validate an uploaded JPG/PNG without trusting its extension."""
    name = filename or getattr(file, "name", None)
    if not name or os.path.splitext(name)[1].lower() not in SUPPORTED_FORMATS:
        raise ValueError("Only JPG, JPEG, and PNG images are supported.")

    if isinstance(file, bytes):
        contents = file
    elif isinstance(file, bytearray):
        contents = bytes(file)
    elif hasattr(file, "getvalue"):
        contents = file.getvalue()
    elif hasattr(file, "read"):
        position = file.tell() if hasattr(file, "tell") else None
        contents = file.read(max_bytes + 1)
        if position is not None and hasattr(file, "seek"):
            file.seek(position)
    else:
        raise ValueError("The uploaded file could not be read.")

    if not isinstance(contents, bytes):
        raise ValueError("The uploaded file did not contain binary image data.")
    if not contents:
        raise ValueError("The uploaded file is empty.")
    if len(contents) > max_bytes:
        raise ValueError(f"Image exceeds the {max_bytes // (1024 * 1024)} MB size limit.")

    validate_image_format(contents, name)
    return contents


def validate_image_format(
    contents: bytes,
    filename: str | None = None,
) -> str:
    """Verify that the bytes contain a supported image and match the extension."""
    expected_format = None
    if filename:
        extension = os.path.splitext(filename)[1].lower()
        expected_format = SUPPORTED_FORMATS.get(extension)
        if expected_format is None:
            raise ValueError("Only JPG, JPEG, and PNG images are supported.")

    try:
        with Image.open(io.BytesIO(contents)) as image:
            actual_format = image.format
            image.verify()
    except (UnidentifiedImageError, OSError, ValueError) as error:
        raise ValueError("The uploaded file is not a valid image or is corrupted.") from error

    if actual_format not in {"JPEG", "PNG"}:
        raise ValueError("Only JPG, JPEG, and PNG images are supported.")
    if expected_format and expected_format != actual_format:
        raise ValueError("The file extension does not match the image format.")
    return actual_format


def validate_image_dimensions(
    image: Image.Image,
    min_dimension: int = MIN_IMAGE_DIMENSION,
    max_pixels: int = MAX_IMAGE_PIXELS,
) -> tuple[int, int]:
    if not isinstance(image, Image.Image):
        raise ValueError("A decoded image is required.")

    width, height = image.size
    if width < min_dimension or height < min_dimension:
        raise ValueError(
            f"Image dimensions must be at least {min_dimension} × {min_dimension} pixels."
        )
    if width * height > max_pixels:
        raise ValueError("Image dimensions exceed the supported pixel limit.")
    return width, height


def detect_fundus_image(
    image: Image.Image,
    detector: Callable[[Image.Image], float] | None = None,
    threshold: float = 0.5,
) -> dict[str, Any]:
    """Use a supplied fundus classifier; never infer retinal origin from appearance."""
    if detector is None:
        return {
            "available": False,
            "is_fundus": None,
            "confidence": None,
            "message": "Fundus-image detection is unavailable: no validated detector is configured.",
        }
    if not 0 <= threshold <= 1:
        raise ValueError("Fundus detection threshold must be between 0 and 1.")

    detector_output = detector(image)
    if isinstance(detector_output, bool):
        raise ValueError("Fundus detector must return a probability, not a boolean.")
    confidence = float(detector_output)
    if not np.isfinite(confidence) or not 0 <= confidence <= 1:
        raise ValueError("Fundus detector must return a finite probability between 0 and 1.")
    return {
        "available": True,
        "is_fundus": confidence >= threshold,
        "confidence": confidence,
        "message": (
            "Image classified as fundus."
            if confidence >= threshold
            else "Image was not classified as fundus."
        ),
    }


def check_blur(image: Image.Image, min_laplacian_variance: float = 8.0) -> dict[str, Any]:
    gray = np.asarray(image.convert("L"), dtype=np.float32)
    if min(gray.shape) < 3:
        return {"passed": False, "score": 0.0, "message": "Image is too small to assess blur."}

    laplacian = (
        gray[:-2, 1:-1]
        + gray[2:, 1:-1]
        + gray[1:-1, :-2]
        + gray[1:-1, 2:]
        - 4 * gray[1:-1, 1:-1]
    )
    score = float(np.var(laplacian))
    passed = score >= min_laplacian_variance
    return {
        "passed": passed,
        "score": round(score, 2),
        "message": "Blur check passed." if passed else "Possible blur detected.",
    }


def check_illumination(
    image: Image.Image,
    minimum: float = 35.0,
    maximum: float = 225.0,
) -> dict[str, Any]:
    brightness = float(np.asarray(image.convert("L"), dtype=np.float32).mean())
    passed = minimum <= brightness <= maximum
    return {
        "passed": passed,
        "score": round(brightness, 2),
        "message": "Illumination check passed." if passed else "Image may be too dark or overexposed.",
    }


def check_contrast(image: Image.Image, minimum: float = 15.0) -> dict[str, Any]:
    contrast = float(np.asarray(image.convert("L"), dtype=np.float32).std())
    passed = contrast >= minimum
    return {
        "passed": passed,
        "score": round(contrast, 2),
        "message": "Contrast check passed." if passed else "Image has low contrast.",
    }


def check_field_of_view(image: Image.Image, minimum_coverage: float = 0.05) -> dict[str, Any]:
    gray = np.asarray(image.convert("L"), dtype=np.uint8)
    coverage = float(np.count_nonzero(gray > 10) / gray.size)
    passed = coverage >= minimum_coverage
    return {
        "passed": passed,
        "coverage": round(coverage, 4),
        "message": (
            "Non-background image area detected."
            if passed
            else "Most of the image is near-black; the field of view may be incomplete."
        ),
        "clinical_assessment": "unavailable",
    }


def check_image_gradability(quality_checks: dict[str, Any]) -> dict[str, str]:
    passed = all(
        quality_checks[name]["passed"]
        for name in ("blur", "illumination", "contrast", "field_of_view")
    )
    return {
        "technical_status": "passed" if passed else "needs_review",
        "clinical_gradability": "unavailable",
        "message": (
            "Basic technical checks passed; clinical gradability has not been validated."
            if passed
            else "One or more basic technical checks failed; upload a clearer image."
        ),
    }


def assess_image_quality(image: Image.Image) -> dict[str, Any]:
    if not isinstance(image, Image.Image):
        return {
            "valid": False,
            "message": "Invalid image format.",
            "issues": ["Image could not be decoded."],
            "clinical_gradability": "unavailable",
        }

    try:
        validate_image_dimensions(image)
    except ValueError as error:
        return {
            "valid": False,
            "width": image.width,
            "height": image.height,
            "message": str(error),
            "issues": [str(error)],
            "clinical_gradability": "unavailable",
        }

    checks = {
        "blur": check_blur(image),
        "illumination": check_illumination(image),
        "contrast": check_contrast(image),
        "field_of_view": check_field_of_view(image),
    }
    issues = [result["message"] for result in checks.values() if not result["passed"]]
    gradability = check_image_gradability(checks)
    return {
        "valid": gradability["technical_status"] == "passed",
        "width": image.width,
        "height": image.height,
        "sharpness": checks["blur"]["score"],
        "brightness": checks["illumination"]["score"],
        "contrast": checks["contrast"]["score"],
        "checks": checks,
        "issues": issues,
        "clinical_gradability": gradability["clinical_gradability"],
        "message": gradability["message"] if not issues else "; ".join(issues),
    }


def assess_image(image: Image.Image) -> dict[str, Any]:
    """Backward-compatible name for the existing quality-check call sites."""
    return assess_image_quality(image)


def render_quality_report(quality: dict[str, Any]) -> None:
    import streamlit as st

    valid = quality.get("valid", False)
    status = "Basic technical checks passed" if valid else "Technical quality issues detected"
    color = "#15803d" if valid else "#b91c1c"
    issues = quality.get("issues", [])
    details = "".join(f"<li>{html.escape(str(issue))}</li>" for issue in issues)
    metrics = (
        f"Sharpness: {quality.get('sharpness', '-')}; "
        f"Brightness: {quality.get('brightness', '-')}; "
        f"Contrast: {quality.get('contrast', '-')}"
    )
    st.markdown(
        f"<div style='padding:1rem;border:1px solid {color};border-radius:12px'>"
        f"<strong style='color:{color}'>{status}</strong><br>"
        f"{html.escape(str(quality.get('message', '')))}<br>"
        f"{html.escape(metrics)}"
        f"<ul>{details}</ul>"
        "<small>These checks do not determine whether an image is retinal or clinically gradable.</small>"
        "</div>",
        unsafe_allow_html=True,
    )
