import Link from "next/link";
import { ArrowRight, Home, UsersRound } from "lucide-react";

const Dashboard = () => {
  return (
    <main className="min-h-full flex-1 bg-muted/30">
      <div className="mx-auto max-w-6xl space-y-8 px-4 py-8 sm:px-6 sm:py-12">
        <header className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <p className="text-sm font-medium text-primary">Space Padi</p>
            <h1 className="mt-2 text-3xl font-semibold tracking-tight">
              Find a space that feels right.
            </h1>
            <p className="mt-2 max-w-2xl text-muted-foreground">
              Explore people to share with and places that could become home.
            </p>
          </div>
          <Link
            href="/dashboard/profile"
            className="inline-flex h-10 items-center gap-2 self-start rounded-lg border bg-background px-4 text-sm font-medium transition-colors hover:bg-muted sm:self-auto"
          >
            View your profile <ArrowRight aria-hidden="true" size={16} />
          </Link>
        </header>

        <section
          aria-labelledby="partners-heading"
          className="space-y-4 rounded-2xl border bg-card p-6 shadow-sm sm:p-8"
        >
          <div className="flex items-start gap-4">
            <span className="flex size-11 shrink-0 items-center justify-center rounded-xl bg-primary/10 text-primary">
              <UsersRound aria-hidden="true" size={22} />
            </span>
            <div>
              <h2
                id="partners-heading"
                className="text-xl font-semibold tracking-tight"
              >
                Space partners &amp; co-renters
              </h2>
              <p className="mt-1 text-sm text-muted-foreground">
                Meet co-tenants and space partners with compatible lifestyles
                and shared-space preferences.
              </p>
            </div>
          </div>
          <div className="rounded-xl border border-dashed bg-muted/20 px-5 py-8 text-center">
            <p className="font-medium">Your people recommendations will show up here</p>
            <p className="mt-1 text-sm text-muted-foreground">
              Complete your profile so we can find people who fit what you are
              looking for.
            </p>
            <Link
              href="/dashboard/profile"
              className="mt-4 inline-flex items-center gap-2 text-sm font-medium text-primary hover:underline"
            >
              Complete your profile <ArrowRight aria-hidden="true" size={16} />
            </Link>
          </div>
        </section>

        <section
          aria-labelledby="spaces-heading"
          className="space-y-4 rounded-2xl border bg-card p-6 shadow-sm sm:p-8"
        >
          <div className="flex items-start gap-4">
            <span className="flex size-11 shrink-0 items-center justify-center rounded-xl bg-primary/10 text-primary">
              <Home aria-hidden="true" size={22} />
            </span>
            <div>
              <h2
                id="spaces-heading"
                className="text-xl font-semibold tracking-tight"
              >
                Houses &amp; spaces for rent
              </h2>
              <p className="mt-1 text-sm text-muted-foreground">
                Browse available homes and shared spaces matched to your needs.
              </p>
            </div>
          </div>
          <div className="rounded-xl border border-dashed bg-muted/20 px-5 py-8 text-center">
            <p className="font-medium">Available rental spaces will show up here</p>
            <p className="mt-1 text-sm text-muted-foreground">
              We&apos;ll show rental options here as they become available.
            </p>
          </div>
        </section>
      </div>
    </main>
  );
};

export default Dashboard;
