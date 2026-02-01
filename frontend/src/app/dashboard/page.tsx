"use client";

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
    MapPin,
    Activity,
    TrendingUp,
    Loader2,
    Globe,
    Waves,
    Info,
    ChevronDown,
    ChevronRight,
    Zap,
    Wind,
    ArrowLeft
} from 'lucide-react';
import Link from 'next/link';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';

// API Configuration
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface PredictionResult {
    region: string;
    predicted_magnitude: number;
    probability_magnitude_4_5_plus: number;
    note: string;
    data_points_used: number;
}

// Global seismic regions
const GLOBAL_REGIONS = {
    'Pacific Ring of Fire': [
        { name: 'Tokyo, Japan', lat: 35.6762, lon: 139.6503 },
        { name: 'Osaka, Japan', lat: 34.6937, lon: 135.5023 },
        { name: 'Manila, Philippines', lat: 14.5995, lon: 120.9842 },
        { name: 'Jakarta, Indonesia', lat: -6.2088, lon: 106.8456 },
        { name: 'San Francisco, USA', lat: 37.7749, lon: -122.4194 },
    ],
    'Americas': [
        { name: 'Los Angeles, USA', lat: 34.0522, lon: -118.2437 },
        { name: 'Mexico City, Mexico', lat: 19.4326, lon: -99.1332 },
        { name: 'Lima, Peru', lat: -12.0464, lon: -77.0428 },
        { name: 'Santiago, Chile', lat: -33.4489, lon: -70.6693 },
    ],
    'Eurasia & Others': [
        { name: 'Istanbul, Turkey', lat: 41.0082, lon: 28.9784 },
        { name: 'Athens, Greece', lat: 37.9838, lon: 23.7275 },
        { name: 'Kathmandu, Nepal', lat: 27.7172, lon: 85.3240 },
        { name: 'New York, USA', lat: 40.7128, lon: -74.0060 },
        { name: 'London, UK', lat: 51.5074, lon: -0.1278 },
    ]
};

const PRESET_LOCATIONS = Object.values(GLOBAL_REGIONS).flat();

// Magnitude Color Scale for Glass UI
const getMagnitudeColor = (magnitude: number): string => {
    if (magnitude < 4.0) return 'text-emerald-300 drop-shadow-[0_0_10px_rgba(110,231,183,0.5)]';
    if (magnitude < 6.0) return 'text-amber-300 drop-shadow-[0_0_10px_rgba(252,211,77,0.5)]';
    return 'text-rose-400 drop-shadow-[0_0_15px_rgba(251,113,133,0.6)]';
};

// Probability Color for Glass UI
const getProbabilityColor = (probability: number): string => {
    if (probability < 0.3) return 'bg-emerald-400 shadow-[0_0_10px_rgba(52,211,153,0.5)]';
    if (probability < 0.7) return 'bg-amber-400 shadow-[0_0_10px_rgba(251,191,36,0.5)]';
    return 'bg-rose-500 shadow-[0_0_15px_rgba(244,63,94,0.6)]';
};

export default function PredictionDashboard() {
    const [latitude, setLatitude] = useState<string>('35.6762');
    const [longitude, setLongitude] = useState<string>('139.6503');
    const [selectedLocationName, setSelectedLocationName] = useState<string>('Tokyo, Japan');
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState<PredictionResult | null>(null);
    const [isRegionsOpen, setIsRegionsOpen] = useState(false);

    const handlePredict = async () => {
        setLoading(true);
        try {
            const response = await fetch(`${API_BASE_URL}/predict`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    latitude: parseFloat(latitude),
                    longitude: parseFloat(longitude),
                }),
            });

            if (!response.ok) throw new Error('Prediction failed');
            const data = await response.json();
            setResult(data);
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen font-sans text-white relative overflow-x-hidden">
            {/* Background Image with Overlay - NEW 4K IMG */}
            <div
                className="fixed inset-0 z-0 bg-cover bg-center bg-no-repeat"
                style={{ backgroundImage: "url('/bg-space-4k.png')" }}
            >
                {/* Glassmorphism gradient overlay for readability */}
                <div className="absolute inset-0 bg-black/30 backdrop-blur-[1px]" />
                <div className="absolute inset-0 bg-gradient-to-t from-black/90 via-transparent to-black/50" />
            </div>

            <div className="relative z-10 container mx-auto max-w-6xl p-4 md:p-8">

                {/* Header Section */}
                <div className="relative mb-8 pt-6 md:pt-12">
                    <Link href="/" className="absolute left-0 top-0 md:-top-2 p-3 text-cyan-400 hover:text-white transition-colors bg-black/20 hover:bg-cyan-500/20 rounded-full border border-white/10 backdrop-blur-md group" title="Back to Home">
                        <ArrowLeft className="w-6 h-6 group-hover:-translate-x-1 transition-transform" />
                    </Link>

                    <div className="text-center space-y-4">
                        <motion.div
                            initial={{ opacity: 0, y: -20 }}
                            animate={{ opacity: 1, y: 0 }}
                            className="inline-flex items-center justify-center py-2 px-4 rounded-full border border-white/10 bg-white/5 backdrop-blur-md shadow-[0_0_15px_rgba(100,200,255,0.2)]"
                        >
                            <Waves className="w-5 h-5 text-cyan-400 mr-2 animate-pulse" />
                            <span className="text-cyan-100/90 font-medium tracking-wide text-sm">SeismoAI Intelligence System</span>
                        </motion.div>

                        <motion.h1
                            initial={{ opacity: 0, scale: 0.95 }}
                            animate={{ opacity: 1, scale: 1 }}
                            transition={{ delay: 0.1 }}
                            className="text-4xl md:text-7xl font-bold text-transparent bg-clip-text bg-gradient-to-b from-white via-blue-100 to-blue-200 drop-shadow-2xl"
                        >
                            Earthquake Prediction
                        </motion.h1>
                        <p className="text-blue-100/70 text-lg max-w-2xl mx-auto font-light leading-relaxed">
                            Advanced algorithmic analysis of global seismic activities powered by LSTM neural networks.
                        </p>
                    </div>
                </div>

                {/* Main Content Grid */}
                <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-8 items-start">

                    {/* LEFT COLUMN: Input & Controls */}
                    <div className="lg:col-span-5 space-y-6">
                        <motion.div
                            initial={{ x: -30, opacity: 0 }}
                            animate={{ x: 0, opacity: 1 }}
                            transition={{ delay: 0.2 }}
                            className="bg-white/5 backdrop-blur-xl border border-white/10 rounded-2xl p-6 shadow-2xl overflow-hidden relative group"
                        >
                            {/* Shiny effect on hover */}
                            <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/5 to-transparent -translate-x-full group-hover:animate-shine pointer-events-none" />

                            <div className="flex items-center space-x-3 mb-6 border-b border-white/10 pb-4">
                                <div className="p-2 bg-gradient-to-br from-cyan-500/20 to-blue-600/20 rounded-lg border border-white/10">
                                    <MapPin className="w-5 h-5 text-cyan-400" />
                                </div>
                                <div>
                                    <h2 className="text-xl font-semibold text-white tracking-tight">Geospatial Input</h2>
                                    {selectedLocationName && (
                                        <p className="text-xs text-cyan-300/80 font-mono mt-0.5">
                                            Target: {selectedLocationName}
                                        </p>
                                    )}
                                </div>
                            </div>

                            <div className="space-y-5">
                                <div className="grid grid-cols-2 gap-4">
                                    <div className="space-y-2">
                                        <label className="text-xs font-medium text-blue-200/60 uppercase tracking-wider">Latitude</label>
                                        <input
                                            type="number"
                                            value={latitude}
                                            onChange={(e) => setLatitude(e.target.value)}
                                            className="w-full bg-black/40 border border-white/10 rounded-xl px-4 py-3 text-white placeholder:text-white/20 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500/50 transition-all font-mono"
                                            placeholder="0.00"
                                            step="0.0001"
                                        />
                                    </div>
                                    <div className="space-y-2">
                                        <label className="text-xs font-medium text-blue-200/60 uppercase tracking-wider">Longitude</label>
                                        <input
                                            type="number"
                                            value={longitude}
                                            onChange={(e) => setLongitude(e.target.value)}
                                            className="w-full bg-black/40 border border-white/10 rounded-xl px-4 py-3 text-white placeholder:text-white/20 focus:outline-none focus:ring-2 focus:ring-cyan-500/50 focus:border-cyan-500/50 transition-all font-mono"
                                            placeholder="0.00"
                                            step="0.0001"
                                        />
                                    </div>
                                </div>

                                <Button
                                    onClick={handlePredict}
                                    disabled={loading}
                                    className="w-full bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white font-bold py-6 rounded-xl shadow-[0_0_20px_rgba(6,182,212,0.4)] border border-white/10 transition-all hover:scale-[1.02] hover:shadow-[0_0_30px_rgba(6,182,212,0.6)]"
                                >
                                    {loading ? (
                                        <span className="flex items-center">
                                            <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                                            Processing...
                                        </span>
                                    ) : (
                                        <span className="flex items-center">
                                            <Zap className="mr-2 h-5 w-5 fill-current" />
                                            Analyze Seismic Risk
                                        </span>
                                    )}
                                </Button>

                                <div className="rounded-xl bg-black/20 border border-white/5 p-4">
                                    <div className="flex justify-between items-center mb-3">
                                        <span className="text-xs font-bold text-white/50 uppercase">Quick Select</span>
                                        <button
                                            onClick={() => setIsRegionsOpen(!isRegionsOpen)}
                                            className="text-xs text-cyan-400 hover:text-cyan-300 transition-colors flex items-center"
                                        >
                                            {isRegionsOpen ? "Collapse" : "Expand All"}
                                            {isRegionsOpen ? <ChevronDown className="w-3 h-3 ml-1" /> : <ChevronRight className="w-3 h-3 ml-1" />}
                                        </button>
                                    </div>

                                    <div className="flex flex-wrap gap-2 mb-3">
                                        {PRESET_LOCATIONS.slice(0, 4).map(loc => (
                                            <button
                                                key={loc.name}
                                                onClick={() => {
                                                    setLatitude(loc.lat.toString());
                                                    setLongitude(loc.lon.toString());
                                                    setSelectedLocationName(loc.name);
                                                }}
                                                className="px-3 py-1.5 text-[10px] sm:text-xs font-medium bg-white/5 hover:bg-cyan-500/20 text-blue-100/80 hover:text-cyan-100 rounded-lg border border-white/5 hover:border-cyan-500/30 transition-all"
                                            >
                                                {loc.name.split(',')[0]}
                                            </button>
                                        ))}
                                    </div>

                                    <AnimatePresence>
                                        {isRegionsOpen && (
                                            <motion.div
                                                initial={{ height: 0, opacity: 0 }}
                                                animate={{ height: "auto", opacity: 1 }}
                                                exit={{ height: 0, opacity: 0 }}
                                                className="overflow-hidden space-y-4 pt-2 border-t border-white/5"
                                            >
                                                {Object.entries(GLOBAL_REGIONS).map(([regionName, locations]) => (
                                                    <div key={regionName}>
                                                        <h4 className="text-[10px] font-bold text-white/40 uppercase mb-2">{regionName}</h4>
                                                        <div className="grid grid-cols-2 gap-2">
                                                            {locations.map(loc => (
                                                                <button
                                                                    key={loc.name}
                                                                    onClick={() => {
                                                                        setLatitude(loc.lat.toString());
                                                                        setLongitude(loc.lon.toString());
                                                                        setSelectedLocationName(loc.name);
                                                                    }}
                                                                    className="text-left px-2 py-1 text-xs text-white/70 hover:bg-white/10 rounded truncate transition-colors"
                                                                >
                                                                    {loc.name}
                                                                </button>
                                                            ))}
                                                        </div>
                                                    </div>
                                                ))}
                                            </motion.div>
                                        )}
                                    </AnimatePresence>
                                </div>
                            </div>
                        </motion.div>
                    </div>

                    {/* RIGHT COLUMN: Results & Stats */}
                    <div className="lg:col-span-7 space-y-6">
                        {result ? (
                            <motion.div
                                initial={{ opacity: 0, scale: 0.95, y: 20 }}
                                animate={{ opacity: 1, scale: 1, y: 0 }}
                                transition={{ type: "spring", stiffness: 100 }}
                            >
                                <div className="bg-white/10 backdrop-blur-2xl border border-white/20 rounded-2xl p-8 shadow-[0_0_50px_rgba(0,0,0,0.5)] relative overflow-hidden h-full">
                                    {/* Background decorative elements */}
                                    <div className="absolute top-0 right-0 p-8 opacity-[0.03]">
                                        <Activity className="w-64 h-64 text-white" />
                                    </div>
                                    <div className="absolute -bottom-20 -right-20 w-64 h-64 bg-cyan-500/20 rounded-full blur-[100px]" />
                                    <div className="absolute -top-20 -left-20 w-64 h-64 bg-blue-500/20 rounded-full blur-[100px]" />

                                    <div className="relative z-10 space-y-6">
                                        <div className="flex items-end justify-between border-b border-white/10 pb-4">
                                            <div>
                                                <h2 className="text-3xl font-bold text-white mb-2">Analysis Report</h2>
                                                <div className="flex items-center text-sm text-cyan-200/70 bg-cyan-900/30 px-3 py-1 rounded-full border border-cyan-500/20 w-fit">
                                                    <Globe className="w-3.5 h-3.5 mr-2" />
                                                    {result.region}
                                                </div>
                                            </div>
                                            <div className="text-right hidden sm:block">
                                                <p className="text-xs text-white/40 uppercase tracking-widest mb-1">Status</p>
                                                <div className="flex items-center text-emerald-400 font-bold">
                                                    <div className="w-2 h-2 bg-emerald-400 rounded-full mr-2 animate-pulse" />
                                                    COMPLETE
                                                </div>
                                            </div>
                                        </div>

                                        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                            {/* Magnitude Card */}
                                            <div className="bg-black/20 rounded-xl p-6 border border-white/5 hover:border-white/10 transition-colors">
                                                <p className="text-sm font-medium text-white/60 mb-1">Predicted Magnitude (Max)</p>
                                                {result.data_points_used > 5 ? (
                                                    <div className="space-y-2">
                                                        <div className={`text-6xl font-black ${getMagnitudeColor(result.predicted_magnitude)} font-mono tracking-tighter`}>
                                                            {result.predicted_magnitude.toFixed(2)}<span className="text-2xl opacity-50 ml-1">M</span>
                                                        </div>
                                                        <p className="text-xs text-white/50 leading-relaxed">
                                                            {result.predicted_magnitude < 4.0 ? 'Microsiesmic activity. Minor tremors expected.' :
                                                                result.predicted_magnitude < 6.0 ? 'Moderate seismic release. Structural caution advised.' :
                                                                    'MAJOR SEISMIC EVENT WARNING. Critical infrastructure risk.'}
                                                        </p>
                                                    </div>
                                                ) : (
                                                    <div className="text-3xl font-bold text-white/30 py-4">Insufficient Data</div>
                                                )}
                                            </div>

                                            {/* Probability Card */}
                                            <div className="bg-black/20 rounded-xl p-6 border border-white/5 hover:border-white/10 transition-colors flex flex-col justify-center">
                                                <p className="text-sm font-medium text-white/60 mb-4">Probability (M ≥ 4.5)</p>
                                                {result.data_points_used > 5 ? (
                                                    <div className="space-y-4">
                                                        <div className="relative h-6 bg-white/10 rounded-full overflow-hidden blur-[0.5px]">
                                                            <motion.div
                                                                initial={{ width: 0 }}
                                                                animate={{ width: `${result.probability_magnitude_4_5_plus * 100}%` }}
                                                                transition={{ duration: 1.5, ease: "circOut" }}
                                                                className={`absolute top-0 left-0 h-full ${getProbabilityColor(result.probability_magnitude_4_5_plus)}`}
                                                            />
                                                        </div>
                                                        <div className="flex justify-between items-end">
                                                            <span className="text-4xl font-bold text-white">{(result.probability_magnitude_4_5_plus * 100).toFixed(0)}%</span>
                                                            <span className="text-xs text-white/40 mb-1 uppercase tracking-wider">Risk Level</span>
                                                        </div>
                                                    </div>
                                                ) : (
                                                    <div className="text-sm text-white/40 italic">Regional seismic history insufficient for probability modeling.</div>
                                                )}
                                            </div>
                                        </div>

                                        <div className="flex items-start gap-4 p-4 bg-cyan-500/10 border border-cyan-500/20 rounded-xl">
                                            <Info className="w-5 h-5 text-cyan-400 mt-0.5 shrink-0" />
                                            <div>
                                                <h4 className="text-sm font-bold text-cyan-100 mb-1">AI Risk Assessment</h4>
                                                <p className="text-xs text-cyan-200/70 leading-relaxed">
                                                    {result.note}
                                                </p>
                                                <div className="mt-2 text-[10px] text-cyan-500/50 font-mono uppercase">
                                                    Processed {result.data_points_used} inputs via TensorFlow Inference
                                                </div>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            </motion.div>
                        ) : (
                            // Empty State / Placeholder
                            <motion.div
                                initial={{ opacity: 0 }}
                                animate={{ opacity: 1 }}
                                className="h-full flex items-center justify-center min-h-[350px] border border-white/5 bg-white/5 backdrop-blur-sm rounded-2xl border-dashed"
                            >
                                <div className="text-center space-y-4 max-w-sm">
                                    <div className="w-20 h-20 bg-white/5 rounded-full flex items-center justify-center mx-auto ring-1 ring-white/20">
                                        <Wind className="w-10 h-10 text-white/20" />
                                    </div>
                                    <h3 className="text-xl font-medium text-white/80">Expert Analysis Ready</h3>
                                    <p className="text-white/40 text-sm">
                                        Enter coordinates or select a region to initiate the deep learning prediction model.
                                    </p>
                                </div>
                            </motion.div>
                        )}
                    </div>
                </div>

                {/* Footer Info Grid - REDUCED GAP */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-6 pb-8">
                    {[
                        { title: "Neural Architecture", desc: "Long Short-Term Memory (LSTM) network processing temporal seismic sequences.", icon: Activity },
                        { title: "Global Telemetry", desc: "Real-time integration with USGS data feeds for instant analysis.", icon: Globe },
                        { title: "Predictive Window", desc: "30-day historical window analysis for ±2° geospatial radius.", icon: TrendingUp }
                    ].map((item, i) => (
                        <div key={i} className="p-6 bg-white/5 backdrop-blur-md rounded-xl border border-white/10 hover:bg-white/10 transition-colors group">
                            <item.icon className="w-8 h-8 text-cyan-500/80 mb-4 group-hover:scale-110 transition-transform" />
                            <h3 className="text-lg font-bold text-white mb-2">{item.title}</h3>
                            <p className="text-sm text-blue-100/60 leading-relaxed">{item.desc}</p>
                        </div>
                    ))}
                </div>

            </div>
        </div>
    );
}
