import { Link } from "react-router-dom";

import { LoginForm } from "@/components/auth/LoginForm";

export function LoginPage() {
  return (
    <div className="flex min-h-screen items-center justify-center bg-muted/20 p-4">
      <div className="space-y-4 text-center">
        <LoginForm />
        <p className="text-sm text-muted-foreground">
          New to AIDEA? <Link className="text-primary underline" to="/register">Create an account</Link>
        </p>
      </div>
    </div>
  );
}
