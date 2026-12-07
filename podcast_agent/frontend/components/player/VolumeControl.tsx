import RoundButton from "@/components/player/RoundButton";
import Slider from "@/components/player/Slider";
import Icon from "@/components/ui/Icon";

// Not on phones: they have buttons for it, and iPhones ignore the page's volume.
export default function VolumeControl({
  volume,
  onChange,
}: {
  volume: number; // 0 to 1
  onChange: (volume: number) => void;
}) {
  const muted = volume === 0;

  return (
    <div className="absolute left-0 hidden items-center gap-2 sm:flex">
      <RoundButton label={muted ? "Unmute" : "Mute"} className="p-2" onClick={() => onChange(muted ? 1 : 0)}>
        <Icon name={muted ? "volumeOff" : "volume"} />
      </RoundButton>
      <Slider
        label="Volume"
        valueText={`${Math.round(volume * 100)}%`}
        className="w-24"
        value={volume}
        max={1}
        onChange={onChange}
      />
    </div>
  );
}
