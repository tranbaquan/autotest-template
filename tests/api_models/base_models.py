"""Base API models and schemas for JSONPlaceholder API."""

from typing import Optional, List, Any, Dict
from pydantic import BaseModel, Field, EmailStr, validator
import logging


class BaseAPIModel(BaseModel):
    """Base model for all API response models."""

    class Config:
        """Pydantic configuration."""
        validate_assignment = True
        extra = 'forbid'
        use_enum_values = True

    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary."""
        return self.dict()

    def to_json(self) -> str:
        """Convert model to JSON string."""
        return self.json()

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """Create model instance from dictionary."""
        return cls(**data)

    @classmethod
    def validate_list(cls, data: List[Dict[str, Any]]) -> List['BaseAPIModel']:
        """Validate a list of dictionaries against the model."""
        return [cls(**item) for item in data]


class CommentModel(BaseAPIModel):
    """Model for comment data from JSONPlaceholder API."""

    postId: int = Field(..., description="ID of the post this comment belongs to", ge=1)
    id: int = Field(..., description="Unique comment ID", ge=1)
    name: str = Field(..., description="Comment title/name", min_length=1)
    email: EmailStr = Field(..., description="Commenter's email address")
    body: str = Field(..., description="Comment content", min_length=1)

    @validator('name')
    def validate_name(cls, v):
        """Validate comment name is not empty or whitespace."""
        if not v or not v.strip():
            raise ValueError('Comment name cannot be empty')
        return v.strip()

    @validator('body')
    def validate_body(cls, v):
        """Validate comment body is not empty or whitespace."""
        if not v or not v.strip():
            raise ValueError('Comment body cannot be empty')
        return v.strip()


class PostModel(BaseAPIModel):
    """Model for post data from JSONPlaceholder API."""

    userId: int = Field(..., description="ID of the user who created the post", ge=1)
    id: int = Field(..., description="Unique post ID", ge=1)
    title: str = Field(..., description="Post title", min_length=1)
    body: str = Field(..., description="Post content", min_length=1)

    @validator('title')
    def validate_title(cls, v):
        """Validate post title is not empty or whitespace."""
        if not v or not v.strip():
            raise ValueError('Post title cannot be empty')
        return v.strip()

    @validator('body')
    def validate_body(cls, v):
        """Validate post body is not empty or whitespace."""
        if not v or not v.strip():
            raise ValueError('Post body cannot be empty')
        return v.strip()


class UserModel(BaseAPIModel):
    """Model for user data from JSONPlaceholder API."""

    id: int = Field(..., description="Unique user ID", ge=1)
    name: str = Field(..., description="User's full name", min_length=1)
    username: str = Field(..., description="Username", min_length=1)
    email: EmailStr = Field(..., description="User's email address")
    phone: Optional[str] = Field(None, description="User's phone number")
    website: Optional[str] = Field(None, description="User's website")

    # Nested models for address and company
    address: Optional[Dict[str, Any]] = Field(None, description="User's address information")
    company: Optional[Dict[str, Any]] = Field(None, description="User's company information")


class AlbumModel(BaseAPIModel):
    """Model for album data from JSONPlaceholder API."""

    userId: int = Field(..., description="ID of the user who owns the album", ge=1)
    id: int = Field(..., description="Unique album ID", ge=1)
    title: str = Field(..., description="Album title", min_length=1)

    @validator('title')
    def validate_title(cls, v):
        """Validate album title is not empty or whitespace."""
        if not v or not v.strip():
            raise ValueError('Album title cannot be empty')
        return v.strip()


class PhotoModel(BaseAPIModel):
    """Model for photo data from JSONPlaceholder API."""

    albumId: int = Field(..., description="ID of the album this photo belongs to", ge=1)
    id: int = Field(..., description="Unique photo ID", ge=1)
    title: str = Field(..., description="Photo title", min_length=1)
    url: str = Field(..., description="Photo URL", min_length=1)
    thumbnailUrl: str = Field(..., description="Photo thumbnail URL", min_length=1)

    @validator('title')
    def validate_title(cls, v):
        """Validate photo title is not empty or whitespace."""
        if not v or not v.strip():
            raise ValueError('Photo title cannot be empty')
        return v.strip()

    @validator('url', 'thumbnailUrl')
    def validate_urls(cls, v):
        """Validate URLs are not empty."""
        if not v or not v.strip():
            raise ValueError('URL cannot be empty')
        return v.strip()


class TodoModel(BaseAPIModel):
    """Model for todo data from JSONPlaceholder API."""

    userId: int = Field(..., description="ID of the user who owns the todo", ge=1)
    id: int = Field(..., description="Unique todo ID", ge=1)
    title: str = Field(..., description="Todo title", min_length=1)
    completed: bool = Field(..., description="Whether the todo is completed")

    @validator('title')
    def validate_title(cls, v):
        """Validate todo title is not empty or whitespace."""
        if not v or not v.strip():
            raise ValueError('Todo title cannot be empty')
        return v.strip()


# Model mapping for easy access
MODEL_MAPPING = {
    'comment': CommentModel,
    'comments': CommentModel,
    'post': PostModel,
    'posts': PostModel,
    'user': UserModel,
    'users': UserModel,
    'album': AlbumModel,
    'albums': AlbumModel,
    'photo': PhotoModel,
    'photos': PhotoModel,
    'todo': TodoModel,
    'todos': TodoModel,
}


class APIResponseValidator:
    """Utility class for validating API responses against models."""

    def __init__(self):
        """Initialize the validator."""
        self.logger = logging.getLogger(__name__)

    def validate_single_item(self, data: Dict[str, Any], model_type: str) -> BaseAPIModel:
        """Validate a single item against a model."""
        model_class = MODEL_MAPPING.get(model_type.lower())
        if not model_class:
            raise ValueError(f"Unknown model type: {model_type}")

        try:
            return model_class(**data)
        except Exception as e:
            self.logger.error(f"Validation failed for {model_type}: {str(e)}")
            raise

    def validate_list_items(self, data: List[Dict[str, Any]], model_type: str) -> List[BaseAPIModel]:
        """Validate a list of items against a model."""
        model_class = MODEL_MAPPING.get(model_type.lower())
        if not model_class:
            raise ValueError(f"Unknown model type: {model_type}")

        validated_items = []
        for i, item in enumerate(data):
            try:
                validated_items.append(model_class(**item))
            except Exception as e:
                self.logger.error(f"Validation failed for {model_type} at index {i}: {str(e)}")
                raise

        return validated_items

    def validate_response_structure(self, data: Any, expected_type: str, is_list: bool = False) -> bool:
        """Validate the structure of an API response."""
        try:
            if is_list:
                if not isinstance(data, list):
                    self.logger.error(f"Expected list but got {type(data).__name__}")
                    return False
                self.validate_list_items(data, expected_type)
            else:
                if not isinstance(data, dict):
                    self.logger.error(f"Expected dict but got {type(data).__name__}")
                    return False
                self.validate_single_item(data, expected_type)

            return True
        except Exception as e:
            self.logger.error(f"Response validation failed: {str(e)}")
            return False

    def get_available_models(self) -> List[str]:
        """Get list of available model types."""
        return list(MODEL_MAPPING.keys())