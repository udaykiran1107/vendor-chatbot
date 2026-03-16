'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { motion } from 'framer-motion';
import { useVendorStore } from '@/lib/store';
import { MessageSquare, Package, TrendingUp, Shield } from 'lucide-react';

export default function Home() {
  const router = useRouter();
  const { isAuthenticated } = useVendorStore();

  useEffect(() => {
    if (isAuthenticated) {
      router.push('/chat');
    }
  }, [isAuthenticated, router]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-600 via-purple-600 to-pink-500">
      <div className="container mx-auto px-4 py-16">
        {/* Hero Section */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center text-white"
        >
          <h1 className="mb-6 text-6xl font-bold">
            Varun Beverages
          </h1>
          <p className="mb-8 text-2xl font-light">
            AI-Powered Vendor Management Platform
          </p>
          <p className="mx-auto mb-12 max-w-2xl text-lg opacity-90">
            Streamline your ordering process with our intelligent chatbot.
            Place orders, track deliveries, and manage your business with ease.
          </p>

          {/* CTA Buttons */}
          <div className="flex justify-center gap-4">
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={() => router.push('/login')}
              className="rounded-full bg-white px-8 py-4 text-lg font-semibold text-blue-600 shadow-2xl hover:shadow-3xl"
            >
              Login
            </motion.button>
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={() => router.push('/register')}
              className="rounded-full border-2 border-white px-8 py-4 text-lg font-semibold text-white hover:bg-white hover:text-blue-600"
            >
              Register
            </motion.button>
          </div>
        </motion.div>

        {/* Features */}
        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="mt-24 grid gap-8 md:grid-cols-2 lg:grid-cols-4"
        >
          {[
            {
              icon: MessageSquare,
              title: 'AI Chat Assistant',
              description: 'Natural language ordering with intelligent responses',
            },
            {
              icon: Package,
              title: 'Order Management',
              description: 'Track orders and manage deliveries in real-time',
            },
            {
              icon: TrendingUp,
              title: 'Analytics Dashboard',
              description: 'Insights into your business performance',
            },
            {
              icon: Shield,
              title: 'Secure & Reliable',
              description: 'Enterprise-grade security for your data',
            },
          ].map((feature, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 + index * 0.1 }}
              className="rounded-2xl bg-white/10 p-8 backdrop-blur-lg"
            >
              <feature.icon className="mb-4 h-12 w-12 text-white" />
              <h3 className="mb-2 text-xl font-bold text-white">
                {feature.title}
              </h3>
              <p className="text-white/80">{feature.description}</p>
            </motion.div>
          ))}
        </motion.div>
      </div>
    </div>
  );
}
