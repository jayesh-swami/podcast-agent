"use client";

import { useRef, useState } from "react";

import Bars from "@/components/Bars";
import Icon from "@/components/Icon";
import Slider from "@/components/Slider";
import { ErrorText } from "@/components/ui";
import { formatDuration } from "@/lib/format";

const SPEEDS = [1, 1.25, 1.5, 2];
const SKIP_S = 15;

const buttonClass =
  "cursor-pointer rounded-full transition hover:bg-white/20 motion-safe:active:scale-90";

// Our own controls around the browser's <audio>, which does the playing. Its events keep
// the state up to date, so the buttons are right even if a headset pauses it.
export default function Player({ src }: { src: string }) {
  const audio = useRef<HTMLAudioElement>(null);
  const [playing, setPlaying] = useState(false);
  const [time, setTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const [speed, setSpeed] = useState(1);
  const [volume, setVolume] = useState(1);
  const [failed, setFailed] = useState(false);

  function toggle() {
    if (playing) audio.current?.pause();
    else audio.current?.play().catch(() => {}); // onError shows why
  }

  function seek(to: number) {
    if (!audio.current) return;
    audio.current.currentTime = to;
    setTime(to); // at once: the audio's own event comes a little later
  }

  function changeVolume(to: number) {
    if (!audio.current) return;
    audio.current.volume = to;
    setVolume(to);
  }

  function nextSpeed() {
    if (!audio.current) return;
    const next = SPEEDS[(SPEEDS.indexOf(speed) + 1) % SPEEDS.length];
    audio.current.playbackRate = next;
    setSpeed(next);
  }

  if (failed) return <ErrorText>The audio could not be loaded. Please reload the page.</ErrorText>;

  return (
    <div className="rounded-2xl border border-zinc-900 bg-zinc-900 text-white dark:border-zinc-800 p-5 shadow-lg motion-safe:animate-rise">
      <audio
        ref={audio}
        src={src}
        preload="metadata"
        onPlay={() => setPlaying(true)}
        onPause={() => setPlaying(false)}
        onTimeUpdate={(e) => setTime(e.currentTarget.currentTime)}
        onDurationChange={(e) => setDuration(e.currentTarget.duration || 0)} // NaN: not known yet
        onError={() => setFailed(true)}
      />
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
        {/* Not on phones: they have buttons for it, and iPhones ignore the page's volume */}
        <div className="absolute left-0 hidden items-center gap-2 sm:flex">
          <button
            type="button"
            onClick={() => changeVolume(volume > 0 ? 0 : 1)}
            aria-label={volume > 0 ? "Mute" : "Unmute"}
            className={`p-2 ${buttonClass}`}
          >
            <Icon name={volume > 0 ? "volume" : "volumeOff"} />
          </button>
          <Slider
            label="Volume"
            valueText={`${Math.round(volume * 100)}%`}
            className="w-24"
            value={volume}
            max={1}
            onChange={changeVolume}
          />
        </div>
        <button
          type="button"
          onClick={() => seek(Math.max(0, time - SKIP_S))}
          aria-label={`Back ${SKIP_S} seconds`}
          className={`size-11 text-sm font-semibold ${buttonClass}`}
        >
          −{SKIP_S}
        </button>
        <button
          type="button"
          onClick={toggle}
          aria-label={playing ? "Pause" : "Play"}
          className="grid size-14 shrink-0 cursor-pointer place-items-center rounded-full bg-orange-600 text-white transition hover:bg-orange-500 motion-safe:hover:scale-105 motion-safe:active:scale-95"
        >
          <Icon name={playing ? "pause" : "play"} className="size-7 fill-current" />
        </button>
        <button
          type="button"
          onClick={() => seek(Math.min(duration, time + SKIP_S))}
          aria-label={`Forward ${SKIP_S} seconds`}
          className={`size-11 text-sm font-semibold ${buttonClass}`}
        >
          +{SKIP_S}
        </button>
        <button
          type="button"
          onClick={nextSpeed}
          aria-label={`Speed ${speed}x`}
          className={`absolute right-0 px-3 py-1.5 text-sm font-semibold ${buttonClass}`}
        >
          {speed}×
        </button>
      </div>
    </div>
  );
}
