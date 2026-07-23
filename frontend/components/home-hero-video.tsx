"use client";

import { useRef, useState } from "react";

export function HomeHeroVideo() {
  const videoRef = useRef<HTMLVideoElement>(null);
  const [isPlaying, setIsPlaying] = useState(true);

  async function togglePlayback() {
    const video = videoRef.current;

    if (!video) {
      return;
    }

    if (video.paused) {
      await video.play();
    } else {
      video.pause();
    }
  }

  return (
    <figure className="home-hero-media">
      <video
        ref={videoRef}
        autoPlay
        loop
        muted
        playsInline
        preload="metadata"
        poster="/media/cjp-mutual-aid-hero-poster.jpg"
        aria-label="Animated mutual-aid delivery at Jantar Mantar"
        onPlay={() => setIsPlaying(true)}
        onPause={() => setIsPlaying(false)}
      >
        <source src="/media/cjp-mutual-aid-hero.mp4" type="video/mp4" />
      </video>
      <figcaption>Jantar Mantar / New Delhi</figcaption>
      <button
        className="video-toggle"
        type="button"
        onClick={togglePlayback}
        aria-label={isPlaying ? "Pause homepage video" : "Play homepage video"}
      >
        {isPlaying ? "Pause film" : "Play film"}
      </button>
    </figure>
  );
}
