import { Inter, Fraunces, JetBrains_Mono } from 'next/font/google';
import { AuthProvider } from '../context/AuthContext';
import '../styles/globals.css';

// Self-hosted at build time: no render-blocking request to Google Fonts
const inter = Inter({ subsets: ['latin'], variable: '--font-inter', display: 'swap' });
const fraunces = Fraunces({ subsets: ['latin'], axes: ['opsz'], variable: '--font-fraunces', display: 'swap' });
const mono = JetBrains_Mono({ subsets: ['latin'], variable: '--font-mono', display: 'swap' });

export const metadata = {
  title: 'Walia Batteries — Admin',
  description: 'Battery warranty claims management',
};

export default function RootLayout({ children }) {
  return (
    <html lang="en" className={`${inter.variable} ${fraunces.variable} ${mono.variable}`}>
      <body>
        <AuthProvider>
          {children}
        </AuthProvider>
      </body>
    </html>
  );
}
