import ErrorPage from "@/components/layout/ErrorPage";

// Any address that isn't one of our pages.
export default function NotFound() {
  return <ErrorPage message="There is nothing at this address." />;
}
