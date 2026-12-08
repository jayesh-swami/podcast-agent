import Icon, { type IconName } from "@/components/ui/Icon";

// An icon on a soft grey square.
export default function IconSquare({ icon }: { icon: IconName }) {
  return (
    <div className="grid size-11 shrink-0 place-items-center rounded-xl bg-zinc-100 text-zinc-700 dark:bg-zinc-800 dark:text-zinc-300">
      <Icon name={icon} />
    </div>
  );
}
