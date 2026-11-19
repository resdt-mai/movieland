import { HERO_SLIDES_COUNT } from "../config";
import type { HeroSlide } from "../types/movie";
import { getJson } from "./http";

interface HeroSlideDto {
  movie_id: string;
  title: string;
  overview: string | null;
  poster_path: string | null;
}

function toHeroSlide(dto: HeroSlideDto): HeroSlide {
  return {
    movieId: dto.movie_id,
    title: dto.title,
    overview: dto.overview,
    posterPath: dto.poster_path,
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
