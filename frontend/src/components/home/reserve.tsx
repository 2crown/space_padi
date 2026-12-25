import Link from "next/link"

const reserve = () => {
  return (
    <section className="w-full max-w-2xl rounded-2xl border bg-card p-8 shadow-sm sm:p-12">
            <p className="text-sm font-medium text-primary">Space Padi</p>
            <h1 className="mt-3 text-3xl font-semibold tracking-tight">
              Find your next shared space.
            </h1>
    
    
            <div className="">
              <p className="mt-4 max-w-xl text-muted-foreground">
              Register and create your profile in a few short steps to search available spaces and space padi.
            </p>
            <Link
              className="mt-8 inline-flex h-11 items-center justify-center rounded-lg bg-primary px-5 text-sm font-medium text-primary-foreground transition-colors hover:bg-primary/90"
              href="/register"
            >
              Register
            </Link>
            </div>
            <div className="">
              <p className="mt-4 max-w-xl text-muted-foreground">
                Login into your account.
              </p>
              <Link
                className="mt-8 inline-flex h-11 items-center justify-center rounded-lg bg-primary px-5 text-sm font-medium text-primary-foreground transition-colors hover:bg-primary/90"
                href="/login"
              >
                Login
              </Link>
            </div>
          </section>
  )
}

export default reserve