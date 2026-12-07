import Icon, { type IconName } from "@/components/ui/Icon";

const GREY = "bg-zinc-100 text-zinc-700 dark:bg-zinc-800 dark:text-zinc-300";

// An icon on a soft-colored square.
export default function IconSquare({ icon, color = GREY }: { icon: IconName; color?: string }) {
  return (
    <div className={`grid size-11 shrink-0 place-items-center rounded-xl ${color}`}>
      <Icon name={icon} />
    </div>
  );
}
