"use client";

import { useEffect, useState, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { TrendingUp, AlertCircle, DollarSign, TrendingDown, BarChart3, Loader2 } from "lucide-react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  Area,
  AreaChart,
} from "recharts";

interface AnalysisResult {
  analysis_id: string;
  recommended_price: number;
  safe_min: number;
  safe_max: number;
  expected_uplift_percent: number;
  current_median_price: number;
  explanation: string;
  charts: {
    revenue_curve: Array<{ price: number; revenue: number }>;
    occupancy_curve: Array<{ price: number; occupancy: number }>;
    historical: Array<{ date: string; price: number; occupied: number }>;
  };
  model_diagnostics: {
    auc: number;
    sample_size: number;
    occupancy_rate: number;
    date_range: {
      start: string;
      end: string;
    };
  };
}

function ResultsContent() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const analysisId = searchParams.get("id");
    
    if (!analysisId) {
      setError("No analysis ID provided");
      setLoading(false);
      return;
    }

    fetchResults(analysisId);
  }, [searchParams]);

  const fetchResults = async (id: string) => {
    try {
      const response = await fetch(`/api/v1/analysis/${id}`);
      
      if (!response.ok) {
        throw new Error("Failed to fetch results");
      }

      const data = await response.json();
      setResult(data);
    } catch (err: any) {
      setError(err.message || "Failed to load results");
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <Loader2 className="h-12 w-12 animate-spin mx-auto mb-4 text-primary" />
          <p className="text-muted-foreground">Loading your results...</p>
        </div>
      </div>
    );
  }

  if (error || !result) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Card className="max-w-md">
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <AlertCircle className="h-5 w-5 text-destructive" />
              Error
            </CardTitle>
            <CardDescription>
              {error || "Results not found"}
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Link href="/app">
              <Button className="w-full">Back to Upload</Button>
            </Link>
          </CardContent>
        </Card>
      </div>
    );
  }

  const upliftColor = result.expected_uplift_percent >= 0 ? "text-green-600" : "text-red-600";
  const UpliftIcon = result.expected_uplift_percent >= 0 ? TrendingUp : TrendingDown;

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
              <Button variant="ghost">New Analysis</Button>
            </Link>
            <Link href="/billing">
              <Button variant="ghost">Billing</Button>
            </Link>
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-12 max-w-6xl">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold mb-4">Your Pricing Recommendations</h1>
          <p className="text-muted-foreground">
            Based on {result.model_diagnostics.sample_size} days of booking data
            ({result.model_diagnostics.date_range.start} to {result.model_diagnostics.date_range.end})
          </p>
        </div>

        {/* Key Metrics */}
        <div className="grid md:grid-cols-3 gap-6 mb-8">
          <Card>
            <CardHeader className="pb-3">
              <CardDescription>Recommended Price</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold text-primary">
                ${result.recommended_price}
              </div>
              <p className="text-sm text-muted-foreground mt-1">
                per night
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-3">
              <CardDescription>Safe Range</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                ${result.safe_min} - ${result.safe_max}
              </div>
              <p className="text-sm text-muted-foreground mt-1">
                97%+ of optimal revenue
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-3">
              <CardDescription>Expected Revenue Impact</CardDescription>
            </CardHeader>
            <CardContent>
              <div className={`text-3xl font-bold flex items-center gap-2 ${upliftColor}`}>
                <UpliftIcon className="h-8 w-8" />
                {result.expected_uplift_percent >= 0 ? '+' : ''}
                {result.expected_uplift_percent.toFixed(1)}%
              </div>
              <p className="text-sm text-muted-foreground mt-1">
                vs current ${result.current_median_price}/night
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Explanation */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle>What This Means</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-muted-foreground leading-relaxed">
              {result.explanation}
            </p>
          </CardContent>
        </Card>

        {/* Charts */}
        <div className="grid md:grid-cols-2 gap-6 mb-8">
          <Card>
            <CardHeader>
              <CardTitle>Price vs Monthly Revenue</CardTitle>
              <CardDescription>
                Expected revenue at different price points
              </CardDescription>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={300}>
                <AreaChart data={result.charts.revenue_curve}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis
                    dataKey="price"
                    label={{ value: 'Price ($)', position: 'insideBottom', offset: -5 }}
                  />
                  <YAxis
                    label={{ value: 'Monthly Revenue ($)', angle: -90, position: 'insideLeft' }}
                  />
                  <Tooltip />
                  <Area
                    type="monotone"
                    dataKey="revenue"
                    stroke="#2563eb"
                    fill="#3b82f6"
                    fillOpacity={0.3}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Price Elasticity</CardTitle>
              <CardDescription>
                How occupancy changes with price
              </CardDescription>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={result.charts.occupancy_curve}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis
                    dataKey="price"
                    label={{ value: 'Price ($)', position: 'insideBottom', offset: -5 }}
                  />
                  <YAxis
                    label={{ value: 'Occupancy Rate', angle: -90, position: 'insideLeft' }}
                    domain={[0, 1]}
                    tickFormatter={(value) => `${(value * 100).toFixed(0)}%`}
                  />
                  <Tooltip
                    formatter={(value: number) => `${(value * 100).toFixed(1)}%`}
                  />
                  <Line
                    type="monotone"
                    dataKey="occupancy"
                    stroke="#16a34a"
                    strokeWidth={2}
                    dot={false}
                  />
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </div>

        {/* Model Diagnostics */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle>Analysis Details</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid md:grid-cols-3 gap-4 text-sm">
              <div>
                <p className="text-muted-foreground">Sample Size</p>
                <p className="font-semibold">{result.model_diagnostics.sample_size} days</p>
              </div>
              <div>
                <p className="text-muted-foreground">Average Occupancy</p>
                <p className="font-semibold">
                  {(result.model_diagnostics.occupancy_rate * 100).toFixed(1)}%
                </p>
              </div>
              <div>
                <p className="text-muted-foreground">Model Quality (AUC)</p>
                <p className="font-semibold">{result.model_diagnostics.auc.toFixed(3)}</p>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* CTA */}
        <div className="text-center">
          <Link href="/app">
            <Button size="lg">
              Run Another Analysis
            </Button>
          </Link>
        </div>
      </main>
    </div>
  );
}

export default function ResultsPage() {
  return (
    <Suspense fallback={
      <div className="min-h-screen flex items-center justify-center">
        <Loader2 className="h-12 w-12 animate-spin text-primary" />
      </div>
    }>
      <ResultsContent />
    </Suspense>
  );
}

