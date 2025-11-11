import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "COMPILAR Agent Console",
  description: "Interactive console for the COMPILAR LangGraph agent.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
