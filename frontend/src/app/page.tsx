'use client';

import { useEffect } from 'react';
import Link from 'next/link';
import { motion } from 'framer-motion';
import ScrollExpandMedia from '@/components/ui/scroll-expansion-hero';
import {
    Activity,
    Brain,
    Globe,
    TrendingUp,
    Shield,
    Zap,
    ArrowRight,
    Database,
    Waves
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';

// Hero content for scroll expansion
const HeroContent = () => {
    return (
        <div className="max-w-6xl mx-auto relative">
            {/* Background Image - Data Visualization - FULLY VISIBLE */}
            <div className="fixed inset-0 -z-10">
                <div
                    className="absolute inset-0 bg-cover bg-center bg-fixed"
                    style={{ backgroundImage: "url('/landing-data.png')" }}
                />
                {/* Lighter overlay for better image visibility */}
                <div className="absolute inset-0 bg-gradient-to-b from-slate-950/40 via-slate-900/30 to-slate-950/40" />
            </div>

            {/* Features Section */}
            <motion.div
                initial={{ opacity: 0, y: 40 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6 }}
                viewport={{ once: true }}
                className="mb-20 relative z-10"
            >
                <h2 className="text-5xl md:text-6xl font-bold text-center text-white mb-6" style={{ textShadow: '0 2px 20px rgba(0,0,0,0.8)' }}>
                    Powered by Deep Learning
                </h2>
                <p className="text-center text-white/90 mb-12 max-w-2xl mx-auto text-lg leading-relaxed" style={{ textShadow: '0 1px 10px rgba(0,0,0,0.7)' }}>
                    Our LSTM neural networks analyze patterns in historical earthquake data to provide
                    statistical estimates of future seismic activity.
                </p>

                <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {[
                        {
                            icon: Brain,
                            title: 'LSTM Neural Networks',
                            description: 'Two specialized models for magnitude regression and probability classification.',
                            color: 'from-purple-500 to-indigo-500'
                        },
                        {
                            icon: Database,
                            title: 'Real USGS Data',
                            description: 'Trained on actual earthquake records from the US Geological Survey.',
                            color: 'from-blue-500 to-cyan-500'
                        },
                        {
                            icon: TrendingUp,
                            title: '30-Day Sequences',
                            description: 'Analyzes 30-day patterns to predict next-day seismic activity.',
                            color: 'from-cyan-500 to-teal-500'
                        },
                        {
                            icon: Globe,
                            title: 'Global Coverage',
                            description: 'Works for any location worldwide with seismic history.',
                            color: 'from-teal-500 to-green-500'
                        },
                        {
                            icon: Zap,
                            title: 'Real-time Predictions',
                            description: 'Get instant predictions based on recent earthquake data.',
                            color: 'from-yellow-500 to-orange-500'
                        },
                        {
                            icon: Shield,
                            title: 'API Ready',
                            description: 'FastAPI backend ready for integration with any application.',
                            color: 'from-orange-500 to-red-500'
                        },
                    ].map((feature, index) => (
                        <motion.div
                            key={feature.title}
                            initial={{ opacity: 0, y: 20 }}
                            whileInView={{ opacity: 1, y: 0 }}
                            transition={{ duration: 0.5, delay: index * 0.1 }}
                            viewport={{ once: true }}
                        >
                            <Card className="p-6 bg-slate-900/50 backdrop-blur-xl border-slate-700/50 hover:bg-slate-800/70 hover:border-cyan-500/40 transition-all duration-300 h-full">
                                <div className={`p-3 bg-gradient-to-br ${feature.color} rounded-xl w-fit mb-4 group-hover:scale-110 transition-transform duration-300`}>
                                    <feature.icon className="w-6 h-6 text-white" />
                                </div>
                                <h3 className="text-lg font-semibold text-white mb-2">{feature.title}</h3>
                                <p className="text-slate-400 text-sm">{feature.description}</p>
                            </Card>
                        </motion.div>
                    ))}
                </div>
            </motion.div>

            {/* How It Works */}
            <motion.div
                initial={{ opacity: 0, y: 40 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6 }}
                viewport={{ once: true }}
                className="mb-20 relative z-10"
            >
                <h2 className="text-5xl md:text-6xl font-bold text-center text-white mb-6" style={{ textShadow: '0 2px 20px rgba(0,0,0,0.8)' }}>
                    How It Works
                </h2>
                <p className="text-center text-white/90 mb-12 max-w-2xl mx-auto text-lg" style={{ textShadow: '0 1px 10px rgba(0,0,0,0.7)' }}>
                    From location input to prediction output in seconds
                </p>

                <div className="grid md:grid-cols-4 gap-4">
                    {[
                        { step: '1', title: 'Enter Coordinates', desc: 'Provide latitude & longitude' },
                        { step: '2', title: 'Fetch Data', desc: 'Get 30 days of seismic data' },
                        { step: '3', title: 'AI Analysis', desc: 'LSTM models process patterns' },
                        { step: '4', title: 'Get Results', desc: 'Magnitude & probability' },
                    ].map((item, index) => (
                        <motion.div
                            key={item.step}
                            initial={{ opacity: 0, x: -20 }}
                            whileInView={{ opacity: 1, x: 0 }}
                            transition={{ duration: 0.5, delay: index * 0.15 }}
                            viewport={{ once: true }}
                            className="relative"
                        >
                            <Card className="p-6 bg-slate-900/50 backdrop-blur-xl border-slate-700/50 text-center hover:border-cyan-500/40 transition-all duration-300">
                                <div className="w-12 h-12 bg-gradient-to-br from-cyan-500 to-blue-600 rounded-full flex items-center justify-center mx-auto mb-4 text-xl font-bold text-white">
                                    {item.step}
                                </div>
                                <h3 className="text-white font-semibold mb-1">{item.title}</h3>
                                <p className="text-slate-400 text-sm">{item.desc}</p>
                            </Card>
                            {index < 3 && (
                                <div className="hidden md:block absolute top-1/2 -right-4 transform -translate-y-1/2 z-10">
                                    <ArrowRight className="w-8 h-8 text-cyan-500/50" />
                                </div>
                            )}
                        </motion.div>
                    ))}
                </div>
            </motion.div>

            {/* CTA */}
            <motion.div
                initial={{ opacity: 0, y: 40 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6 }}
                viewport={{ once: true }}
                className="text-center mb-20 relative z-10"
            >
                <Card className="p-12 bg-slate-900/40 backdrop-blur-md border-white/10 overflow-hidden relative shadow-2xl group hover:border-white/20 transition-all duration-500">
                    {/* Glow effect */}
                    <div className="absolute inset-0 bg-gradient-to-br from-cyan-500/5 via-transparent to-blue-500/5 group-hover:from-cyan-500/10 group-hover:to-blue-500/10 transition-colors duration-500" />
                    <div className="absolute top-0 left-1/2 -translate-x-1/2 w-1/2 h-px bg-gradient-to-r from-transparent via-white/20 to-transparent" />

                    <div className="relative z-10">
                        <h2 className="text-5xl md:text-6xl font-bold text-white mb-6" style={{ textShadow: '0 2px 20px rgba(0,0,0,0.8)' }}>
                            Ready to Explore?
                        </h2>
                        <p className="text-white/90 mb-8 max-w-xl mx-auto text-lg leading-relaxed" style={{ textShadow: '0 1px 10px rgba(0,0,0,0.7)' }}>
                            Try our prediction dashboard to get AI-powered earthquake forecasts for any location.
                        </p>
                        <Link href="/dashboard">
                            <Button size="lg" className="bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white px-8 py-6 text-lg shadow-lg shadow-cyan-500/30 hover:shadow-cyan-500/50 transition-all duration-300">
                                <Activity className="w-5 h-5 mr-2" />
                                Open Dashboard
                                <ArrowRight className="w-5 h-5 ml-2" />
                            </Button>
                        </Link>
                    </div>
                </Card>
            </motion.div>

            {/* Footer */}
            <footer className="border-t border-slate-700/50 pt-8 pb-4 relative z-10">
                <div className="text-center">
                    <div className="flex items-center justify-center gap-2 mb-4">
                        <div className="p-2 bg-gradient-to-br from-cyan-500 to-blue-600 rounded-lg">
                            <Waves className="w-5 h-5 text-white" />
                        </div>
                        <span className="text-xl font-bold text-white">SeismoAI</span>
                    </div>
                    <p className="text-slate-400 text-sm">
                        AI-Powered Earthquake Prediction with LSTM Neural Networks
                    </p>
                    <p className="text-slate-500 text-xs mt-4">
                        ⚠️ This is a statistical estimate and NOT a real earthquake forecast.
                    </p>
                </div>
            </footer>
        </div>
    );
};

export default function LandingPage() {
    useEffect(() => {
        window.scrollTo(0, 0);
    }, []);

    return (
        <div className="min-h-screen bg-slate-950">
            <ScrollExpandMedia
                mediaType="image"
                mediaSrc="/landing-texture.png"
                bgImageSrc="/bg-space.png"
                title="SeismoAI Predict Tomorrow"
                date="LSTM Neural Networks"
                scrollToExpand="↓ Scroll to Explore ↓"
                textBlend
            >
                <HeroContent />
            </ScrollExpandMedia>
        </div>
    );
}
