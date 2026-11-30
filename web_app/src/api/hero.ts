import { HERO_SLIDES_COUNT } from "../config";
import type { HeroSlide, TitleType } from "../types/movie";
import { getJson } from "./http";
import { toGenre } from "./movies";
import type { GenreDto } from "./movies";

const TITLES_PATH = "/titles";

interface HeroSlideDto {
  title_id: string;
  title_type: TitleType;
  name: string;
  overview: string;
  poster_path: string;
  backdrop_path: string;
  year: number | null;
  genres: GenreDto[];
}

function toHeroSlide(dto: HeroSlideDto): HeroSlide {
  return {
    movieId: dto.title_id,
    titleType: dto.title_type,
    title: dto.name,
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
    `${TITLES_PATH}/hero_slides`,
    {
      params: { count: HERO_SLIDES_COUNT, title_type: "MOVIE" },
      signal,
    },
  );
  return data.slides.map(toHeroSlide);
}
