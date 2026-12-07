"use client";

import PlayButton from "@/components/player/PlayButton";
import RoundButton from "@/components/player/RoundButton";
import Slider from "@/components/player/Slider";
import VolumeControl from "@/components/player/VolumeControl";
import Bars from "@/components/ui/Bars";
import ErrorText from "@/components/ui/ErrorText";
import { useAudio } from "@/hooks/useAudio";
import { formatDuration } from "@/lib/format";

const SKIP_S = 15;

// Our own controls around the browser's <audio>.
export default function Player({ src }: { src: string }) {
  const audio = useAudio();
  const { playing, time, duration, speed, volume, seek } = audio;

  if (audio.failed) {
    return <ErrorText>The audio could not be loaded. Please reload the page.</ErrorText>;
  }

  return (
    <div className="rounded-2xl border border-zinc-900 bg-zinc-900 p-5 text-white shadow-lg motion-safe:animate-rise dark:border-zinc-800">
      <audio ref={audio.ref} src={src} preload="metadata" {...audio.events} />
      <Bars moving={playing} className="h-12 justify-center text-orange-400" />
      <Slider
        label="Position"
        valueText={formatDuration(time)}
        className="mt-4 w-full"
        value={time}
        max={duration}
        onChange={seek}
      />
      <div className="mt-2 flex justify-between text-sm tabular-nums">
        <span>{formatDuration(time)}</span>
        <span>{formatDuration(duration)}</span>
      </div>
      <div className="relative mt-1 flex items-center justify-center gap-2">
        <VolumeControl volume={volume} onChange={audio.changeVolume} />
        <RoundButton label={`Back ${SKIP_S} seconds`} className="size-11" onClick={() => seek(time - SKIP_S)}>
          −{SKIP_S}
        </RoundButton>
        <PlayButton playing={playing} onClick={audio.toggle} />
        <RoundButton label={`Forward ${SKIP_S} seconds`} className="size-11" onClick={() => seek(time + SKIP_S)}>
          +{SKIP_S}
        </RoundButton>
        <RoundButton label={`Speed ${speed}x`} className="absolute right-0 px-3 py-1.5" onClick={audio.nextSpeed}>
          {speed}×
        </RoundButton>
      </div>
    </div>
  );
}
