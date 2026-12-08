"use client";

import type { ReactNode } from "react";

import PlayButton from "@/components/player/PlayButton";
import Slider from "@/components/player/Slider";
import { useAudio } from "@/hooks/useAudio";
import { formatDuration } from "@/lib/format";

// A play button and a slider in a card, for pages that are about something else.
export default function MiniPlayer({
  src,
  label,
  preload,
  children,
}: {
  src: string;
  label: string;
  preload: "metadata" | "none"; // none: nothing is loaded until it's played
  children: ReactNode; // what it plays
}) {
  const audio = useAudio();

  return (
    <div className="flex items-center gap-4 rounded-2xl border border-zinc-900 bg-zinc-900 p-5 text-white shadow-lg motion-safe:animate-rise dark:border-zinc-800">
      <audio ref={audio.ref} src={src} preload={preload} {...audio.events} />
      <PlayButton playing={audio.playing} onClick={audio.toggle} />
      <div className="min-w-0 flex-1">
        <div className="text-xs font-semibold tracking-wider text-orange-400 uppercase">{label}</div>
        {children}
        {audio.failed && <div className="text-sm text-red-300">The audio could not be loaded.</div>}
        {/* Invisible until the length is known, so nothing jumps when it appears */}
        <div
          className={`flex items-center gap-3 text-sm tabular-nums ${audio.duration ? "" : "invisible"}`}
        >
          <Slider
            label="Position"
            valueText={formatDuration(audio.time)}
            className="min-w-0 flex-1"
            value={audio.time}
            max={audio.duration}
            onChange={audio.seek}
          />
          {formatDuration(audio.duration - audio.time)}
        </div>
      </div>
    </div>
  );
}
