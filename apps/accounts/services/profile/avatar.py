import io
import os
import uuid

from django.core.files.base import ContentFile
from django.db import transaction
from PIL import Image, ImageOps, UnidentifiedImageError

from apps.accounts.constants import AVATAR_ALLOWED_EXTENSIONS, AVATAR_ALLOWED_MIME_TYPES, AVATAR_MAX_DIMENSION, AVATAR_MAX_SIZE_BYTES, AVATAR_OUTPUT_DIMENSION
from apps.accounts.exceptions import ValidationError
from apps.accounts.models.profile import UserProfile
from apps.accounts.models.user import User
from apps.accounts.services.profile.profile_manager import UserProfileService


class AvatarService:
    THUMBNAIL_DIMENSION = AVATAR_OUTPUT_DIMENSION // 2
    WEBP_QUALITY = 85

    @staticmethod
    def validate(*, uploaded_file):
        if uploaded_file is None:
            raise ValidationError(message="No file provided.", code="avatar_missing")
        if uploaded_file.size > AVATAR_MAX_SIZE_BYTES:
            raise ValidationError(message="Avatar file is too large.", code="avatar_too_large", details={"max_bytes": AVATAR_MAX_SIZE_BYTES})
        name = getattr(uploaded_file, "name", "") or ""
        extension = name.rsplit(".", 1)[-1].lower() if "." in name else ""
        if extension not in AVATAR_ALLOWED_EXTENSIONS:
            raise ValidationError(message="Unsupported avatar extension.", code="avatar_invalid_extension", details={"allowed": list(AVATAR_ALLOWED_EXTENSIONS)})
        content_type = getattr(uploaded_file, "content_type", "") or ""
        if content_type not in AVATAR_ALLOWED_MIME_TYPES:
            raise ValidationError(message="Unsupported avatar content type.", code="avatar_invalid_mime", details={"allowed": list(AVATAR_ALLOWED_MIME_TYPES)})
        return uploaded_file

    @staticmethod
    def _open_image(uploaded_file):
        try:
            image = Image.open(uploaded_file)
            image.load()
        except (UnidentifiedImageError, OSError):
            raise ValidationError(message="File is not a valid image.", code="avatar_invalid_image")
        if image.width > AVATAR_MAX_DIMENSION or image.height > AVATAR_MAX_DIMENSION:
            raise ValidationError(message="Image dimensions are too large.", code="avatar_dimensions_too_large", details={"max_dimension": AVATAR_MAX_DIMENSION})
        return image

    @staticmethod
    def _normalize(image, dimension):
        if image.mode not in ("RGB", "RGBA"):
            image = image.convert("RGBA" if image.mode in ("LA", "P") else "RGB")
        square = ImageOps.fit(image, (dimension, dimension), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
        if square.mode == "RGBA":
            background = Image.new("RGB", square.size, (255, 255, 255))
            background.paste(square, mask=square.split()[-1])
            square = background
        return square

    @staticmethod
    def _to_webp_bytes(image):
        buffer = io.BytesIO()
        image.save(buffer, format="WEBP", quality=AvatarService.WEBP_QUALITY, method=6)
        buffer.seek(0)
        return buffer.read()

    @staticmethod
    @transaction.atomic
    def upload(*, user, uploaded_file, updated_by=None):
        AvatarService.validate(uploaded_file=uploaded_file)
        image = AvatarService._open_image(uploaded_file)
        main = AvatarService._normalize(image, AVATAR_OUTPUT_DIMENSION)
        thumb = AvatarService._normalize(image, AvatarService.THUMBNAIL_DIMENSION)
        main_bytes = AvatarService._to_webp_bytes(main)
        thumb_bytes = AvatarService._to_webp_bytes(thumb)
        key = uuid.uuid4().hex
        filename = f"{user.id}/{key}.webp"
        thumb_filename = f"{user.id}/{key}_thumb.webp"
        avatar_field = user.avatar
        avatar_field.save(filename, ContentFile(main_bytes), save=False)
        user.avatar = avatar_field
        user.updated_by = updated_by or user
        user.save(update_fields=["avatar", "updated_by", "updated_at"])
        thumb_field = user.avatar.storage
        thumb_path = os.path.join(os.path.dirname(filename), os.path.basename(thumb_filename))
        thumb_field.save(thumb_path, ContentFile(thumb_bytes))
        profile = UserProfileService.get(user=user)
        profile.avatar_url = user.avatar.url if user.avatar else ""
        profile.updated_by = updated_by or user
        profile.save(update_fields=["avatar_url", "updated_by", "updated_at"])
        return {"avatar_url": user.avatar.url if user.avatar else "", "thumbnail_url": thumb_field.url(thumb_path), "width": AVATAR_OUTPUT_DIMENSION, "height": AVATAR_OUTPUT_DIMENSION, "size_bytes": len(main_bytes)}

    @staticmethod
    @transaction.atomic
    def remove(*, user, updated_by=None):
        profile = UserProfileService.get(user=user)
        if user.avatar:
            user.avatar.delete(save=False)
            user.avatar = None
            user.updated_by = updated_by or user
            user.save(update_fields=["avatar", "updated_by", "updated_at"])
        profile.avatar_url = ""
        profile.updated_by = updated_by or user
        profile.save(update_fields=["avatar_url", "updated_by", "updated_at"])
        return {"removed": True}