"use client";

import PlayButton from "@/components/player/PlayButton";
import Slider from "@/components/player/Slider";
import { useAudio } from "@/hooks/useAudio";
import { formatDuration } from "@/lib/format";

// The start of a real episode, for anyone without an account (public/sample.mp3).
export default function SampleEpisode() {
  const audio = useAudio();
  if (audio.failed) return null; // the page is fine without it

  return (
    <div className="flex items-center gap-4 rounded-2xl border border-zinc-900 bg-zinc-900 p-4 text-white shadow-lg motion-safe:animate-rise dark:border-zinc-800">
      <audio ref={audio.ref} src="/sample.mp3" preload="metadata" {...audio.events} />
      <PlayButton playing={audio.playing} onClick={audio.toggle} />
      <div className="min-w-0 flex-1">
        <div className="text-xs font-semibold tracking-wider text-orange-400 uppercase">
          Hear a sample
        </div>
        <div className="font-semibold">New space missions</div>
        <div className="flex items-center gap-3 text-sm tabular-nums">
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
