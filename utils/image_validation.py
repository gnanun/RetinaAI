import textwrap
import numpy as np
from PIL import Image
import streamlit as st


def assess_image(image):
    """
    Performs basic retinal-image quality checks.
    This is not a retinal-image classifier.
    """
    if not isinstance(image, Image.Image):
        return {
            "valid": False,
            "message": "Invalid image format.",
            "issues": [],
        }

    image = image.convert("RGB")
    width, height = image.size

    if width < 100 or height < 100:
        return {
            "valid": False,
            "message": "Image resolution is too low.",
            "issues": ["Low resolution"],
        }

    array = np.asarray(image, dtype=np.float32)
    gray = np.mean(array, axis=2)

    # Sharpness estimation using image gradients
    gx = np.diff(gray, axis=1)
    gy = np.diff(gray, axis=0)
    sharpness = float((np.var(gx) + np.var(gy)) / 2)

    # Brightness and contrast
    brightness = float(np.mean(gray))
    contrast = float(np.std(gray))

    issues = []
    if sharpness < 8:
        issues.append("Possible blur detected")
    if brightness < 35:
        issues.append("Image may be too dark")
    if brightness > 225:
        issues.append("Image may be overexposed")
    if contrast < 15:
        issues.append("Image has low contrast")

    return {
        "valid": len(issues) == 0,
        "width": width,
        "height": height,
        "sharpness": round(sharpness, 2),
        "brightness": round(brightness, 2),
        "contrast": round(contrast, 2),
        "issues": issues,
        "message": "Basic quality checks passed." if not issues else "; ".join(issues),
    }


def render_quality_report(quality: dict):
    """
    Renders a polished glass quality report using the RetinaAI design system.
    Call this on any page after running assess_image(image).
    """
    valid = quality.get("valid", False)
    issues = quality.get("issues", [])

    # Icons
    shield_icon = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/></svg>'
    alert_icon = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/></svg>'

    status_cls = "q-pass" if valid else "q-fail"
    status_icon = shield_icon if valid else alert_icon
    status_text = "Quality checks passed" if valid else "Quality issues detected"

    issues_html = ""
    if issues:
        issues_html = (
            "<div class='quality-issues'>"
            + "".join(f"<span class='quality-issue'>• {issue}</span>" for issue in issues)
            + "</div>"
        )

    html = f"""
    <div class="quality-panel">
      <div class="quality-header">
        <span class="q-pill {status_cls}">{status_icon} {status_text}</span>
        <span class="quality-message">{quality.get('message', '')}</span>
      </div>
      <div class="quality-metrics">
        <span class="q-pill q-metric">Sharpness: {quality.get('sharpness', '-')}</span>
        <span class="q-pill q-metric">Brightness: {quality.get('brightness', '-')}</span>
        <span class="q-pill q-metric">Contrast: {quality.get('contrast', '-')}</span>
      </div>
      {issues_html}
    </div>
    """
    st.markdown(textwrap.dedent(html).strip(), unsafe_allow_html=True)
