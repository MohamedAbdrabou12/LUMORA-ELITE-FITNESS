import { useState } from "react";

import { heroVideo } from "~/content/media";

/**
 * Muted, looping background video with poster. Swapping the video means replacing the
 * files in MEDIA_BASE/video. If the video can't load, the poster (or the brand surface)
 * remains, so the hero never breaks. Motion is reduced via CSS for users who ask for it.
 */
export function HeroVideo({ label }: { label: string }) {
  const [failed, setFailed] = useState(false);
  return (
    <div
      className="absolute inset-0 -z-10 overflow-hidden bg-surface"
      aria-hidden={failed ? true : undefined}
    >
      {!failed ? (
        <video
          className="size-full object-cover opacity-45 motion-reduce:hidden"
          autoPlay
          muted
          loop
          playsInline
          preload="metadata"
          poster={heroVideo.poster}
          aria-label={label}
          onError={() => setFailed(true)}
        >
          <source src={heroVideo.webm} type="video/webm" onError={() => undefined} />
          <source src={heroVideo.mp4} type="video/mp4" onError={() => setFailed(true)} />
          <track kind="captions" src={heroVideo.captions} srcLang="en" label="English" />
        </video>
      ) : null}
      {/* Gradient keeps text readable over any frame (and is the fallback on its own). */}
      <div className="absolute inset-0 bg-gradient-to-t from-bg via-bg/70 to-bg/30" />
    </div>
  );
}
