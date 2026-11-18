import { Container } from "./container";

export function PlayerSection() {
  return (
    <section aria-labelledby="player-title" className="py-8">
      <Container>
        <h2 id="player-title" className="mb-4 text-2xl font-bold">
          Смотреть онлайн
        </h2>
        <div className="flex aspect-video w-full items-center justify-center rounded-xl bg-neutral-900 text-neutral-500">
          Плеер появится позже
        </div>
      </Container>
    </section>
  );
}
