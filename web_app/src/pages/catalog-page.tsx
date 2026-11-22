import { Container } from "../components/container";
import { PagedCatalog } from "../components/paged-catalog";

export function CatalogPage() {
  return (
    <Container className="py-8">
      <h1 className="mb-6 text-3xl font-bold">Все фильмы</h1>
      <PagedCatalog basePath="/movies" />
    </Container>
  );
}
