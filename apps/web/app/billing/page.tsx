"use client";

import { useEffect, useState } from "react";
import { useSession } from "next-auth/react";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useToast } from "@/components/ui/use-toast";
import { TrendingUp, Check, Loader2, CreditCard } from "lucide-react";
import AuthForm from "@/components/AuthForm";
import UserMenu from "@/components/UserMenu";

interface SubscriptionStatus {
  is_subscribed: boolean;
  status?: string;
  current_period_end?: string;
  analyses_remaining?: number;
}

export default function BillingPage() {
  const { data: session, status: sessionStatus } = useSession();
  const [status, setStatus] = useState<SubscriptionStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [checkoutLoading, setCheckoutLoading] = useState(false);
  const { toast } = useToast();

  useEffect(() => {
    fetchStatus();
  }, []);

  const fetchStatus = async () => {
    try {
      const response = await fetch('/api/v1/billing/status');
      if (response.ok) {
        const data = await response.json();
        setStatus(data);
      }
    } catch (error) {
      console.error('Failed to fetch subscription status:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSubscribe = async () => {
    setCheckoutLoading(true);

    try {
      const response = await fetch('/api/v1/billing/create-checkout-session', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          success_url: `${window.location.origin}/billing?success=true`,
          cancel_url: `${window.location.origin}/billing?canceled=true`,
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to create checkout session');
      }

      const data = await response.json();
      window.location.href = data.checkout_url;
    } catch (error: any) {
      toast({
        title: "Checkout failed",
        description: error.message || "Please try again later",
        variant: "destructive",
      });
      setCheckoutLoading(false);
    }
  };

  if (loading || sessionStatus === "loading") {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loader2 className="h-12 w-12 animate-spin text-primary" />
      </div>
    );
  }

  // Show auth form if not signed in
  if (!session) {
    return (
      <div className="min-h-screen bg-background">
        {/* Header */}
        <header className="border-b">
          <div className="container mx-auto px-4 py-4 flex justify-between items-center">
            <Link href="/" className="flex items-center space-x-2">
              <TrendingUp className="h-6 w-6 text-primary" />
              <span className="text-xl font-bold">StayPricer</span>
            </Link>
            <nav className="space-x-4">
              <Link href="/app">
                <Button variant="ghost">Upload CSV</Button>
              </Link>
            </nav>
          </div>
        </header>

        {/* Sign In Required */}
        <main className="container mx-auto px-4 py-12 max-w-2xl">
          <div className="text-center mb-8">
            <h1 className="text-4xl font-bold mb-4">Sign In to View Billing</h1>
            <p className="text-muted-foreground text-lg">
              Create an account or sign in to manage your subscription
            </p>
          </div>
          <AuthForm callbackUrl="/billing" />
        </main>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <Link href="/" className="flex items-center space-x-2">
            <TrendingUp className="h-6 w-6 text-primary" />
            <span className="text-xl font-bold">StayPricer</span>
          </Link>
          <nav className="flex items-center space-x-4">
            <Link href="/app">
              <Button variant="ghost">Upload CSV</Button>
            </Link>
            <UserMenu />
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-12 max-w-4xl">
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold mb-4">Pricing Plans</h1>
          <p className="text-muted-foreground text-lg">
            Choose the plan that works for you
          </p>
        </div>

        <div className="grid md:grid-cols-2 gap-6">
          {/* Free Plan */}
          <Card className={status?.is_subscribed ? "opacity-60" : ""}>
            <CardHeader>
              <CardTitle>Free</CardTitle>
              <CardDescription>Perfect for trying out StayPricer</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="mb-6">
                <div className="text-4xl font-bold mb-2">$0</div>
                <p className="text-muted-foreground">One-time analysis</p>
              </div>
              
              <ul className="space-y-3 mb-6">
                <li className="flex items-start gap-2">
                  <Check className="h-5 w-5 text-green-600 mt-0.5" />
                  <span>1 pricing analysis</span>
                </li>
                <li className="flex items-start gap-2">
                  <Check className="h-5 w-5 text-green-600 mt-0.5" />
                  <span>Full recommendations & charts</span>
                </li>
                <li className="flex items-start gap-2">
                  <Check className="h-5 w-5 text-green-600 mt-0.5" />
                  <span>Revenue impact forecast</span>
                </li>
              </ul>

              {!status?.is_subscribed && status?.analyses_remaining !== undefined && (
                <div className="text-sm text-muted-foreground mb-4">
                  {status.analyses_remaining > 0 ? (
                    <span className="text-green-600 font-medium">
                      {status.analyses_remaining} free analysis remaining
                    </span>
                  ) : (
                    <span className="text-amber-600 font-medium">
                      Free analysis used
                    </span>
                  )}
                </div>
              )}

              <Link href="/app">
                <Button
                  variant="outline"
                  className="w-full"
                  disabled={status?.is_subscribed || status?.analyses_remaining === 0}
                >
                  {status?.analyses_remaining === 0 ? 'No Analyses Remaining' : 'Get Started'}
                </Button>
              </Link>
            </CardContent>
          </Card>

          {/* Pro Plan */}
          <Card className={status?.is_subscribed ? "border-primary shadow-lg" : ""}>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                Pro
                {status?.is_subscribed && (
                  <span className="text-xs bg-primary text-primary-foreground px-2 py-1 rounded">
                    Active
                  </span>
                )}
              </CardTitle>
              <CardDescription>For serious Airbnb hosts</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="mb-6">
                <div className="text-4xl font-bold mb-2">$29</div>
                <p className="text-muted-foreground">per month</p>
              </div>
              
              <ul className="space-y-3 mb-6">
                <li className="flex items-start gap-2">
                  <Check className="h-5 w-5 text-green-600 mt-0.5" />
                  <span className="font-medium">Unlimited analyses</span>
                </li>
                <li className="flex items-start gap-2">
                  <Check className="h-5 w-5 text-green-600 mt-0.5" />
                  <span>Full recommendations & charts</span>
                </li>
                <li className="flex items-start gap-2">
                  <Check className="h-5 w-5 text-green-600 mt-0.5" />
                  <span>Revenue impact forecast</span>
                </li>
                <li className="flex items-start gap-2">
                  <Check className="h-5 w-5 text-green-600 mt-0.5" />
                  <span>Priority support</span>
                </li>
              </ul>

              {status?.is_subscribed ? (
                <div>
                  <Button variant="outline" className="w-full" disabled>
                    <Check className="mr-2 h-4 w-4" />
                    Subscribed
                  </Button>
                  {status.current_period_end && (
                    <p className="text-sm text-muted-foreground text-center mt-2">
                      Renews on {new Date(status.current_period_end).toLocaleDateString()}
                    </p>
                  )}
                </div>
              ) : (
                <Button
                  className="w-full"
                  onClick={handleSubscribe}
                  disabled={checkoutLoading}
                >
                  {checkoutLoading ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Loading...
                    </>
                  ) : (
                    <>
                      <CreditCard className="mr-2 h-4 w-4" />
                      Subscribe Now
                    </>
                  )}
                </Button>
              )}
            </CardContent>
          </Card>
        </div>

        {/* FAQ */}
        <div className="mt-16">
          <h2 className="text-2xl font-bold text-center mb-8">
            Frequently Asked Questions
          </h2>
          
          <div className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Can I cancel anytime?</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-muted-foreground">
                  Yes! You can cancel your subscription at any time. You'll continue to have access
                  until the end of your billing period.
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Is my data secure?</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-muted-foreground">
                  Absolutely. Your booking data is encrypted and never shared with third parties.
                  We only use it to generate your pricing recommendations.
                </p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="text-lg">What payment methods do you accept?</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-muted-foreground">
                  We accept all major credit cards through Stripe, our secure payment processor.
                </p>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>
    </div>
  );
}

