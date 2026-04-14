import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Leader Agent",
  description: "Local web chat agent MVP",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
