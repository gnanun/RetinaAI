from __future__ import annotations

from typing import Any

import numpy as np
from PIL import Image

from config import DR_CLASSES, IMAGE_SIZE


def _tensorflow():
    try:
        import tensorflow as tf
    except ImportError as error:
        raise RuntimeError("TensorFlow is required to generate Grad-CAM.") from error
    return tf


def _convolutional_layers(layers, tf):
    found = []
    for layer in layers:
        if isinstance(layer, (tf.keras.layers.Conv2D, tf.keras.layers.DepthwiseConv2D)):
            found.append(layer)
        if isinstance(layer, tf.keras.Model):
            found.extend(_convolutional_layers(layer.layers, tf))
    return found


def _image_batch(image: Image.Image, input_shape, tf) -> Any:
    if not isinstance(image, Image.Image):
        raise ValueError("A decoded image is required for Grad-CAM.")
    height, width = input_shape[-3:-1]
    target_size = (
        int(height) if height is not None else IMAGE_SIZE[0],
        int(width) if width is not None else IMAGE_SIZE[1],
    )
    pixels = tf.convert_to_tensor(np.asarray(image.convert("RGB"), dtype=np.uint8))
    resized = tf.image.resize_with_pad(pixels, target_size[0], target_size[1])
    return tf.expand_dims(tf.cast(resized, tf.float32), axis=0)


def generate_gradcam(
    model,
    image: Image.Image,
    class_index: int | None = None,
    layer_name: str | None = None,
) -> np.ndarray:
    tf = _tensorflow()
    if len(DR_CLASSES) != 5:
        raise ValueError("Grad-CAM requires the configured five-class DR model.")

    conv_layers = _convolutional_layers(model.layers, tf)
    if layer_name:
        matches = [layer for layer in conv_layers if layer.name == layer_name]
        if not matches:
            raise ValueError(f"Convolutional layer not found: {layer_name}")
        target_layer = matches[-1]
    elif conv_layers:
        target_layer = conv_layers[-1]
    else:
        raise ValueError("The supplied model has no supported convolutional layer.")

    batch = tf.convert_to_tensor(_image_batch(image, model.input_shape, tf))
    nested_backbone = next(
        (
            (index, layer)
            for index, layer in enumerate(model.layers)
            if isinstance(layer, tf.keras.Model)
            and target_layer in layer.layers
        ),
        None,
    )
    with tf.GradientTape() as tape:
        if nested_backbone:
            backbone_index, backbone = nested_backbone
            feature_model = tf.keras.Model(
                backbone.inputs,
                [target_layer.output, backbone.output],
            )
            conv_outputs, features = feature_model(batch, training=False)
            for layer in model.layers[backbone_index + 1 :]:
                if isinstance(layer, tf.keras.layers.InputLayer):
                    continue
                if isinstance(layer, (tf.keras.layers.Dropout, tf.keras.layers.BatchNormalization)):
                    features = layer(features, training=False)
                else:
                    features = layer(features)
            predictions = features
        else:
            feature_model = tf.keras.Model(
                model.inputs,
                [target_layer.output, model.output],
            )
            conv_outputs, predictions = feature_model(batch, training=False)

        if predictions.shape.rank != 2 or predictions.shape[-1] != len(DR_CLASSES):
            raise ValueError("Grad-CAM model output must contain five class scores.")
        if class_index is None:
            class_index = int(tf.argmax(predictions[0]).numpy())
        if not 0 <= class_index < len(DR_CLASSES):
            raise ValueError("Class index must be between 0 and 4.")
        class_score = predictions[:, class_index]

    gradients = tape.gradient(class_score, conv_outputs)
    if gradients is None:
        raise ValueError("Could not compute Grad-CAM gradients for the selected layer.")
    weights = tf.reduce_mean(gradients, axis=(1, 2), keepdims=True)
    heatmap = tf.reduce_sum(weights * conv_outputs, axis=-1)[0]
    heatmap = tf.maximum(heatmap, 0)
    maximum = tf.reduce_max(heatmap)
    if float(maximum.numpy()) <= 0:
        raise ValueError("Grad-CAM produced an empty heatmap for this prediction.")
    heatmap = (heatmap / maximum).numpy()
    resized = Image.fromarray(np.uint8(heatmap * 255)).resize(
        image.size,
        getattr(Image, "Resampling", Image).BILINEAR,
    )
    return np.asarray(resized, dtype=np.float32) / 255.0


def overlay_gradcam(
    image: Image.Image,
    heatmap: np.ndarray,
    alpha: float = 0.4,
) -> Image.Image:
    if not 0 <= alpha <= 1:
        raise ValueError("Overlay opacity must be between 0 and 1.")
    if not isinstance(image, Image.Image):
        raise ValueError("A decoded image is required for the Grad-CAM overlay.")
    values = np.asarray(heatmap, dtype=np.float32)
    if values.shape != (image.height, image.width):
        raise ValueError("Heatmap dimensions must match the source image.")
    if not np.isfinite(values).all() or np.any(values < 0) or np.any(values > 1):
        raise ValueError("Heatmap values must be finite and between 0 and 1.")

    source = np.asarray(image.convert("RGB"), dtype=np.float32)
    color_map = np.zeros_like(source)
    color_map[..., 0] = values * 255
    color_map[..., 1] = np.maximum(0, 1 - np.abs(values - 0.5) * 2) * values * 80
    blended = source * (1 - alpha) + color_map * alpha
    return Image.fromarray(np.clip(blended, 0, 255).astype(np.uint8))


def visualize_gradcam(
    image: Image.Image,
    heatmap: np.ndarray,
    alpha: float = 0.4,
) -> Image.Image:
    return overlay_gradcam(image, heatmap, alpha=alpha)
