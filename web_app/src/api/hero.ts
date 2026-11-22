import { HERO_SLIDES_COUNT } from "../config";
import type { HeroSlide } from "../types/movie";
import { getJson } from "./http";
import { toGenre } from "./movies";
import type { GenreDto } from "./movies";

interface HeroSlideDto {
  movie_id: string;
  title: string;
  overview: string;
  poster_path: string;
  backdrop_path: string;
  year: number | null;
  genres: GenreDto[];
}

function toHeroSlide(dto: HeroSlideDto): HeroSlide {
  return {
    movieId: dto.movie_id,
    title: dto.title,
    overview: dto.overview,
    backdropPath: dto.backdrop_path,
    year: dto.year,
    genres: dto.genres.map(toGenre),
  };
}
export async function getHeroSlides(
  signal?: AbortSignal,
): Promise<HeroSlide[]> {
  const data = await getJson<{ slides: HeroSlideDto[] }>(
    "/movies/hero_slides",
    {
      params: { count: HERO_SLIDES_COUNT },
      signal,
    },
  );
  return data.slides.map(toHeroSlide);
}
