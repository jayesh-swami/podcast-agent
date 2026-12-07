import Icon from "@/components/ui/Icon";

export default function PlayButton({ playing, onClick }: { playing: boolean; onClick: () => void }) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-label={playing ? "Pause" : "Play"}
      className="grid size-14 shrink-0 cursor-pointer place-items-center rounded-full bg-orange-600 text-white transition hover:bg-orange-500 motion-safe:hover:scale-105 motion-safe:active:scale-95"
    >
      <Icon name={playing ? "pause" : "play"} className="size-7 fill-current" />
    </button>
  );
}
