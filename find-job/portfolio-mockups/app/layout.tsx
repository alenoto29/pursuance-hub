import type { Metadata } from 'next';
import { Geist, Geist_Mono } from 'next/font/google';
import './globals.css';

const geistSans = Geist({
  variable: '--font-geist-sans',
  subsets: ['latin'],
});

const geistMono = Geist_Mono({
  variable: '--font-geist-mono',
  subsets: ['latin'],
});

export const metadata: Metadata = {
  metadataBase: new URL(
    'https://alessandro-noto-lab.notoalessandro01.chatgpt.site',
  ),
  title: 'Alessandro Noto — Portfolio Experiments',
  description: 'Five visual systems for an AI systems builder portfolio.',
  openGraph: {
    title: 'Alessandro Noto — Portfolio Experiments',
    description:
      'Five original ways to prove the work of an AI systems builder.',
    images: [
      {
        url: '/og.png',
        width: 1731,
        height: 909,
        alt: 'Alessandro Noto — Build useful machines.',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Alessandro Noto — Portfolio Experiments',
    description:
      'Five original ways to prove the work of an AI systems builder.',
    images: ['/og.png'],
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body
        className={`${geistSans.variable} ${geistMono.variable} antialiased`}
      >
        {children}
      </body>
    </html>
  );
}
