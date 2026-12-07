import Pitch from "@/components/login/Pitch";
import SignInForm from "@/components/login/SignInForm";

export default function LoginPage() {
  return (
    // Side by side on a computer; on a phone, the form below
    <div className="mx-auto grid max-w-sm grid-cols-1 gap-8 sm:mt-12 sm:max-w-none sm:grid-cols-2 sm:items-center">
      <Pitch />
      <SignInForm />
    </div>
  );
}
