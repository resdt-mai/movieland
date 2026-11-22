import type { ReactNode } from "react";
import { useState } from "react";

const MAX_RETRIES = 1;

interface PosterImageProps {
  src: string | null;
  fallback: ReactNode;
  className?: string;
}

function RetryingImage({
  src,
  fallback,
  className,
}: PosterImageProps & { src: string }) {
  const [attempt, setAttempt] = useState(0);

  if (attempt > MAX_RETRIES) {
    return <>{fallback}</>;
  }

  return (
    <img
      src={attempt === 0 ? src : `${src}?retry=${attempt}`}
      alt=""
      loading="lazy"
      decoding="async"
      fetchPriority="low"
      onError={() => setAttempt((current) => current + 1)}
      className={className}
    />
  );
}

export function PosterImage({ src, fallback, className }: PosterImageProps) {
  if (!src) {
    return <>{fallback}</>;
  }

  return (
    <RetryingImage
      key={src}
      src={src}
      fallback={fallback}
      className={className}
    />
  );
}
