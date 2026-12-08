import MiniPlayer from "@/components/player/MiniPlayer";

// The start of a real episode, for anyone without an account (public/sample.mp3).
export default function SampleEpisode() {
  return (
    <MiniPlayer src="/sample.mp3" label="Hear a sample" preload="metadata">
      <div className="font-semibold">New space missions</div>
    </MiniPlayer>
  );
}
