import type { ReactNode } from "react";
import { useEffect, useRef, useState } from "react";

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
  const imgRef = useRef<HTMLImageElement>(null);
  const failed = attempt > MAX_RETRIES;
  const currentSrc = attempt === 0 ? src : `${src}?retry=${attempt}`;

  useEffect(() => {
    const img = imgRef.current;
    if (!img) {
      return;
    }


    if (!img.hasAttribute("src")) {
      img.setAttribute("src", currentSrc);
    }

    return () => {
      img.removeAttribute("src");
    };
  }, [currentSrc]);

  if (failed) {
    return <>{fallback}</>;
  }

  return (
    <img
      ref={imgRef}
      src={currentSrc}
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
