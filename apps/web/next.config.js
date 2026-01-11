/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  output: process.env.NODE_ENV === 'production' ? 'standalone' : undefined,
  async rewrites() {
    const apiUrl = process.env.API_URL || process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
    return [
      // Proxy to FastAPI backend (v1 endpoints)
      {
        source: '/api/v1/:path*',
        destination: apiUrl + '/v1/:path*',
      },
      // Proxy ONLY our custom auth endpoints to FastAPI
      // NextAuth routes (session, providers, signin, etc.) will be handled by Next.js
      {
        source: '/api/auth/register',
        destination: apiUrl + '/auth/register',
      },
      {
        source: '/api/auth/login',
        destination: apiUrl + '/auth/login',
      },
    ];
  },
};

module.exports = nextConfig;
