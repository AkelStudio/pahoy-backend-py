from django.core.exceptions import ValidationError
from django.core.files.images import get_image_dimensions


def validate_image_dimensions(image):
    # Minimum and Maximum limits (in pixels)
    min_width, min_height = 400, 400
    max_width, max_height = 2000, 2000

    width, height = get_image_dimensions(image)

    # Note: get_image_dimensions returns (None, None) if the file isn't a valid image
    if not width or not height:
        raise ValidationError("Uploaded file is not a valid image.")

    if width < min_width or height < min_height:
        raise ValidationError(
            f"Image is too small ({width}x{height}px). Minimum dimensions are {min_width}x{min_height}px."
        )

    if width > max_width or height > max_height:
        raise ValidationError(
            f"Image is too large ({width}x{height}px). Maximum dimensions are {max_width}x{max_height}px."
        )