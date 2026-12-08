import { useEffect, useRef, useState, type SyntheticEvent } from "react";

const SPEEDS = [1, 1.25, 1.5, 2];

type AudioEvent = SyntheticEvent<HTMLAudioElement>;

// Controls an <audio ref={ref} {...events}>, which does the playing. Its events keep the
// state up to date, so the buttons are right even if a headset pauses it.
export function useAudio() {
  const ref = useRef<HTMLAudioElement>(null);
  const [playing, setPlaying] = useState(false);
  const [time, setTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const [speed, setSpeed] = useState(1);
  const [volume, setVolume] = useState(1);
  const [failed, setFailed] = useState(false);

  // The audio may have loaded before React started listening to its events
  useEffect(() => setDuration(ref.current?.duration || 0), []);

  const events = {
    onPlay: () => setPlaying(true),
    onPause: () => setPlaying(false),
    onTimeUpdate: (e: AudioEvent) => setTime(e.currentTarget.currentTime),
    onDurationChange: (e: AudioEvent) => setDuration(e.currentTarget.duration || 0), // NaN: not known yet
    onError: () => setFailed(true),
  };

  function toggle() {
    if (playing) ref.current?.pause();
    else ref.current?.play().catch(() => {}); // onError shows why
  }

  function seek(to: number) {
    if (!ref.current) return;
    const inside = Math.min(Math.max(to, 0), duration);
    ref.current.currentTime = inside;
    setTime(inside); // at once: the audio's own event comes a little later
  }

  function changeVolume(to: number) {
    if (!ref.current) return;
    ref.current.volume = to;
    setVolume(to);
  }

  function nextSpeed() {
    if (!ref.current) return;
    const next = SPEEDS[(SPEEDS.indexOf(speed) + 1) % SPEEDS.length];
    ref.current.playbackRate = next;
    setSpeed(next);
  }

  return { ref, events, playing, time, duration, speed, volume, failed, toggle, seek, changeVolume, nextSpeed };
}
