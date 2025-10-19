import { Link } from "react-router-dom";

import { RegisterForm } from "@/components/auth/RegisterForm";

export function RegisterPage() {
  return (
    <div className="flex min-h-screen items-center justify-center bg-muted/20 p-4">
      <div className="space-y-4 text-center">
        <RegisterForm />
        <p className="text-sm text-muted-foreground">
          Already have an account? <Link className="text-primary underline" to="/login">Sign in</Link>
        </p>
      </div>
    </div>
  );
}
