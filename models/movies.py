from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, FiniteFloat


class GenreResponse(BaseModel):
    model_config = ConfigDict(strict=True)

    name: str


class MovieResponse(BaseModel):
    model_config = ConfigDict(strict=True)

    id: int = Field(gt=0)
    name: str
    description: str
    image_url: str | None = Field(alias="imageUrl")
    price: FiniteFloat
    # Existing catalog entries can exceed the Swagger range.
    rating: FiniteFloat
    location: Literal["MSK", "SPB"]
    published: bool
    created_at: AwareDatetime = Field(alias="createdAt")
    genre_id: int = Field(alias="genreId", gt=0)
    genre: GenreResponse


class MoviesPage(BaseModel):
    model_config = ConfigDict(strict=True)

    movies: list[MovieResponse]
    count: int = Field(ge=0)
    page: int = Field(ge=1)
    page_size: int = Field(alias="pageSize", ge=1, le=20)
    page_count: int = Field(alias="pageCount", ge=0)
