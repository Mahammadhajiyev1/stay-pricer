"use client";

import { useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { useSession } from "next-auth/react";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useToast } from "@/components/ui/use-toast";
import SignInButton from "@/components/SignInButton";
import UserMenu from "@/components/UserMenu";
import { Upload, Download, TrendingUp, Loader2 } from "lucide-react";

export default function AppPage() {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [dragActive, setDragActive] = useState(false);
  const router = useRouter();
  const { toast } = useToast();
  const { data: session } = useSession();

  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  }, []);

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      e.stopPropagation();
      setDragActive(false);

      if (e.dataTransfer.files && e.dataTransfer.files[0]) {
        const droppedFile = e.dataTransfer.files[0];
        if (droppedFile.name.endsWith(".csv")) {
          setFile(droppedFile);
        } else {
          toast({
            title: "Invalid file type",
            description: "Please upload a CSV file",
            variant: "destructive",
          });
        }
      }
    },
    [toast]
  );

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleSubmit = async () => {
    if (!file) {
      toast({
        title: "No file selected",
        description: "Please select a CSV file to upload",
        variant: "destructive",
      });
      return;
    }

    setUploading(true);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch("/api/v1/analyze", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || "Analysis failed");
      }

      const result = await response.json();

      // Store result ID and navigate to results page
      router.push(`/app/results?id=${result.analysis_id}`);
    } catch (error: any) {
      console.error("Upload error:", error);
      toast({
        title: "Analysis failed",
        description: error.message || "Please check your CSV format and try again",
        variant: "destructive",
      });
    } finally {
      setUploading(false);
    }
  };

  const downloadTemplate = () => {
    window.open("/api/v1/template", "_blank");
  };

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
            <Link href="/billing">
              <Button variant="ghost">Billing</Button>
            </Link>
            {session ? <UserMenu /> : <SignInButton />}
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-12 max-w-3xl">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold mb-4">Upload Your Booking Data</h1>
          <p className="text-muted-foreground text-lg">
            Get AI-powered pricing recommendations in seconds
          </p>
        </div>

        <Card className="mb-6">
          <CardHeader>
            <CardTitle>Step 1: Prepare Your CSV</CardTitle>
            <CardDescription>We support multiple formats including Airbnb exports:</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="bg-primary/10 p-4 rounded-md border-2 border-primary/30">
                <p className="font-semibold mb-2 text-primary">✨ Airbnb Export (Recommended)</p>
                <p className="text-sm text-muted-foreground">
                  Download your reservation data directly from Airbnb and upload it here. We'll
                  automatically detect and process it!
                </p>
              </div>

              <div className="bg-muted p-4 rounded-md">
                <p className="font-semibold mb-2">Format A: Daily Occupancy</p>
                <code className="text-sm">date, price, occupied</code>
                <p className="text-sm text-muted-foreground mt-2">
                  One row per day with occupancy status (0 or 1)
                </p>
              </div>

              <div className="bg-muted p-4 rounded-md">
                <p className="font-semibold mb-2">Format B: Per-Booking</p>
                <code className="text-sm">check_in, check_out, nightly_price</code>
                <p className="text-sm text-muted-foreground mt-2">
                  One row per booking with check-in and check-out dates
                </p>
              </div>

              <Button variant="outline" className="w-full" onClick={downloadTemplate}>
                <Download className="mr-2 h-4 w-4" />
                Download CSV Template
              </Button>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Step 2: Upload Your CSV</CardTitle>
            <CardDescription>Drag and drop or click to select your file</CardDescription>
          </CardHeader>
          <CardContent>
            <div
              className={`border-2 border-dashed rounded-lg p-12 text-center transition-colors ${
                dragActive ? "border-primary bg-primary/5" : "border-muted-foreground/25"
              }`}
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
            >
              <input
                type="file"
                accept=".csv"
                onChange={handleFileChange}
                className="hidden"
                id="file-upload"
              />
              <label htmlFor="file-upload" className="cursor-pointer flex flex-col items-center">
                <Upload className="h-12 w-12 text-muted-foreground mb-4" />
                {file ? (
                  <>
                    <p className="text-lg font-medium mb-2">{file.name}</p>
                    <p className="text-sm text-muted-foreground">
                      {(file.size / 1024).toFixed(2)} KB
                    </p>
                    <Button
                      variant="link"
                      className="mt-2"
                      onClick={(e) => {
                        e.preventDefault();
                        setFile(null);
                      }}
                    >
                      Remove file
                    </Button>
                  </>
                ) : (
                  <>
                    <p className="text-lg font-medium mb-2">
                      Drop your CSV here or click to browse
                    </p>
                    <p className="text-sm text-muted-foreground">Maximum file size: 10MB</p>
                  </>
                )}
              </label>
            </div>

            <Button
              className="w-full mt-6"
              size="lg"
              onClick={handleSubmit}
              disabled={!file || uploading}
            >
              {uploading ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Analyzing...
                </>
              ) : (
                <>Analyze Pricing</>
              )}
            </Button>
          </CardContent>
        </Card>

        <div className="mt-8 p-4 bg-muted/50 rounded-lg">
          <p className="text-sm text-muted-foreground text-center">
            <strong>Privacy Note:</strong> Your data is analyzed securely and not shared with third
            parties.
          </p>
        </div>
      </main>
    </div>
  );
}
