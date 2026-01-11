"use client";

import Link from "next/link";
import { useSession } from "next-auth/react";
import { Button } from "@/components/ui/button";
import SignInButton from "@/components/SignInButton";
import UserMenu from "@/components/UserMenu";
import { ArrowRight, TrendingUp, DollarSign, BarChart3 } from "lucide-react";

export default function Home() {
  const { data: session } = useSession();

  return (
    <div className="min-h-screen">
      {/* Header */}
      <header className="border-b">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <div className="flex items-center space-x-2">
            <TrendingUp className="h-6 w-6 text-primary" />
            <span className="text-xl font-bold">StayPricer</span>
          </div>
          <nav className="flex items-center space-x-4">
            <Link href="/app">
              <Button variant="ghost">Launch App</Button>
            </Link>
            {session ? <UserMenu /> : <SignInButton />}
          </nav>
        </div>
      </header>

      {/* Hero Section */}
      <section className="py-20 px-4">
        <div className="container mx-auto max-w-4xl text-center">
          <h1 className="text-5xl font-bold mb-6 bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
            Maximize Your Airbnb Revenue with AI-Powered Pricing
          </h1>
          <p className="text-xl text-muted-foreground mb-8">
            Upload your booking history and get data-driven price recommendations that optimize for
            occupancy and revenue.
          </p>
          <Link href="/app">
            <Button size="lg" className="text-lg px-8">
              Get Started Free
              <ArrowRight className="ml-2 h-5 w-5" />
            </Button>
          </Link>
          <p className="text-sm text-muted-foreground mt-4">
            1 free analysis • No credit card required
          </p>
        </div>
      </section>

      {/* Features */}
      <section className="py-20 px-4 bg-muted/50">
        <div className="container mx-auto max-w-6xl">
          <h2 className="text-3xl font-bold text-center mb-12">How It Works</h2>
          <div className="grid md:grid-cols-3 gap-8">
            <div className="bg-card p-6 rounded-lg shadow-sm">
              <div className="h-12 w-12 bg-primary/10 rounded-lg flex items-center justify-center mb-4">
                <DollarSign className="h-6 w-6 text-primary" />
              </div>
              <h3 className="text-xl font-semibold mb-2">Upload Your Data</h3>
              <p className="text-muted-foreground">
                Simply upload your Airbnb booking history CSV. We support multiple formats and make
                it easy.
              </p>
            </div>

            <div className="bg-card p-6 rounded-lg shadow-sm">
              <div className="h-12 w-12 bg-primary/10 rounded-lg flex items-center justify-center mb-4">
                <BarChart3 className="h-6 w-6 text-primary" />
              </div>
              <h3 className="text-xl font-semibold mb-2">AI Analysis</h3>
              <p className="text-muted-foreground">
                Our algorithm analyzes price elasticity, seasonality, and occupancy patterns to find
                your optimal price.
              </p>
            </div>

            <div className="bg-card p-6 rounded-lg shadow-sm">
              <div className="h-12 w-12 bg-primary/10 rounded-lg flex items-center justify-center mb-4">
                <TrendingUp className="h-6 w-6 text-primary" />
              </div>
              <h3 className="text-xl font-semibold mb-2">Get Recommendations</h3>
              <p className="text-muted-foreground">
                Receive actionable pricing recommendations with expected revenue impact and safe
                ranges.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Benefits */}
      <section className="py-20 px-4">
        <div className="container mx-auto max-w-4xl">
          <h2 className="text-3xl font-bold text-center mb-12">What You Get</h2>
          <div className="space-y-6">
            <div className="flex gap-4">
              <div className="text-primary text-2xl">✓</div>
              <div>
                <h3 className="font-semibold text-lg">Recommended Base Price</h3>
                <p className="text-muted-foreground">
                  A single, revenue-optimized price point backed by data.
                </p>
              </div>
            </div>
            <div className="flex gap-4">
              <div className="text-primary text-2xl">✓</div>
              <div>
                <h3 className="font-semibold text-lg">Safe Price Range</h3>
                <p className="text-muted-foreground">
                  Min/max boundaries where you'll still capture most of your potential revenue.
                </p>
              </div>
            </div>
            <div className="flex gap-4">
              <div className="text-primary text-2xl">✓</div>
              <div>
                <h3 className="font-semibold text-lg">Revenue Impact Forecast</h3>
                <p className="text-muted-foreground">
                  Expected monthly revenue change compared to your current pricing.
                </p>
              </div>
            </div>
            <div className="flex gap-4">
              <div className="text-primary text-2xl">✓</div>
              <div>
                <h3 className="font-semibold text-lg">Plain-English Explanations</h3>
                <p className="text-muted-foreground">
                  Understand your listing's price sensitivity and demand patterns.
                </p>
              </div>
            </div>
            <div className="flex gap-4">
              <div className="text-primary text-2xl">✓</div>
              <div>
                <h3 className="font-semibold text-lg">Interactive Charts</h3>
                <p className="text-muted-foreground">
                  Visualize price elasticity and occupancy relationships.
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-20 px-4 bg-primary text-primary-foreground">
        <div className="container mx-auto max-w-3xl text-center">
          <h2 className="text-3xl font-bold mb-4">Ready to Optimize Your Pricing?</h2>
          <p className="text-lg mb-8 opacity-90">
            Get your first analysis free. No credit card required.
          </p>
          <Link href="/app">
            <Button size="lg" variant="secondary" className="text-lg px-8">
              Upload Your CSV Now
              <ArrowRight className="ml-2 h-5 w-5" />
            </Button>
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t py-8 px-4">
        <div className="container mx-auto text-center text-muted-foreground">
          <p>© {new Date().getFullYear()} StayPricer. Built for Airbnb hosts.</p>
        </div>
      </footer>
    </div>
  );
}
