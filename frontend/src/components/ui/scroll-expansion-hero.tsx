'use client';

import {
    useEffect,
    useRef,
    useState,
    ReactNode,
    TouchEvent,
    WheelEvent,
} from 'react';
import Image from 'next/image';
import { motion } from 'framer-motion';

interface ScrollExpandMediaProps {
    mediaType?: 'video' | 'image';
    mediaSrc: string;
    posterSrc?: string;
    bgImageSrc: string;
    title?: string;
    date?: string;
    scrollToExpand?: string;
    textBlend?: boolean;
    children?: ReactNode;
}

const ScrollExpandMedia = ({
    mediaType = 'video',
    mediaSrc,
    posterSrc,
    bgImageSrc,
    title,
    date,
    scrollToExpand,
    textBlend,
    children,
}: ScrollExpandMediaProps) => {
    const [scrollProgress, setScrollProgress] = useState<number>(0);
    const [showContent, setShowContent] = useState<boolean>(false);
    const [mediaFullyExpanded, setMediaFullyExpanded] = useState<boolean>(false);
    const [touchStartY, setTouchStartY] = useState<number>(0);
    const [isMobileState, setIsMobileState] = useState<boolean>(false);

    const [targetProgress, setTargetProgress] = useState<number>(0);
    const requestRef = useRef<number | undefined>(undefined);
    const sectionRef = useRef<HTMLDivElement | null>(null);

    // Smooth scroll configuration
    const SMOOTH_FACTOR = 0.08; // Lower = smoother/slower inertia, Higher = snappier

    // Animation Loop for Smooth Scrolling
    useEffect(() => {
        const animateScroll = () => {
            setScrollProgress(prev => {
                const diff = targetProgress - prev;
                // Stop animation if we're very close to target to save resources
                if (Math.abs(diff) < 0.001) return targetProgress;
                return prev + diff * SMOOTH_FACTOR;
            });
            requestRef.current = requestAnimationFrame(animateScroll);
        };
        requestRef.current = requestAnimationFrame(animateScroll);
        return () => {
            if (requestRef.current) cancelAnimationFrame(requestRef.current);
        };
    }, [targetProgress]);

    useEffect(() => {
        setScrollProgress(0);
        setTargetProgress(0);
        setShowContent(false);
        setMediaFullyExpanded(false);
    }, [mediaType]);

    useEffect(() => {
        const handleWheel = (e: WheelEvent) => {
            if (mediaFullyExpanded && e.deltaY < 0 && window.scrollY <= 5) {
                setMediaFullyExpanded(false);
                setTargetProgress(0.99); // Slightly pull back to trigger re-entry
                e.preventDefault();
            } else if (!mediaFullyExpanded) {
                e.preventDefault();
                // Normalized delta to handle different input devices more consistently
                const delta = Math.sign(e.deltaY) * Math.min(Math.abs(e.deltaY), 100);
                const scrollDelta = delta * 0.0015; // Adjusted sensitivity

                setTargetProgress(prev => {
                    const newTarget = Math.min(Math.max(prev + scrollDelta, 0), 1);

                    // Logic triggers based on TARGET, not current (avoid delay)
                    if (newTarget >= 0.99) {
                        setMediaFullyExpanded(true);
                        setShowContent(true);
                    } else if (newTarget < 0.75) {
                        setShowContent(false);
                    }
                    return newTarget;
                });
            }
        };

        const handleTouchStart = (e: TouchEvent) => {
            setTouchStartY(e.touches[0].clientY);
        };

        const handleTouchMove = (e: TouchEvent) => {
            if (!touchStartY) return;

            const touchY = e.touches[0].clientY;
            const deltaY = touchStartY - touchY;

            if (mediaFullyExpanded && deltaY < -20 && window.scrollY <= 5) {
                setMediaFullyExpanded(false);
                setTargetProgress(0.99);
                e.preventDefault();
            } else if (!mediaFullyExpanded) {
                e.preventDefault();
                const scrollFactor = deltaY < 0 ? 0.008 : 0.005;
                const scrollDelta = deltaY * scrollFactor;

                setTargetProgress(prev => {
                    const newTarget = Math.min(Math.max(prev + scrollDelta, 0), 1);

                    if (newTarget >= 0.99) {
                        setMediaFullyExpanded(true);
                        setShowContent(true);
                    } else if (newTarget < 0.75) {
                        setShowContent(false);
                    }
                    return newTarget;
                });
                setTouchStartY(touchY);
            }
        };

        const handleTouchEnd = (): void => {
            setTouchStartY(0);
        };

        const handleScroll = (): void => {
            if (!mediaFullyExpanded) {
                window.scrollTo(0, 0);
            }
        };

        window.addEventListener('wheel', handleWheel as unknown as EventListener, {
            passive: false,
        });
        window.addEventListener('scroll', handleScroll as EventListener);
        window.addEventListener(
            'touchstart',
            handleTouchStart as unknown as EventListener,
            { passive: false }
        );
        window.addEventListener(
            'touchmove',
            handleTouchMove as unknown as EventListener,
            { passive: false }
        );
        window.addEventListener('touchend', handleTouchEnd as EventListener);

        return () => {
            window.removeEventListener('wheel', handleWheel as unknown as EventListener);
            window.removeEventListener('scroll', handleScroll as EventListener);
            window.removeEventListener('touchstart', handleTouchStart as unknown as EventListener);
            window.removeEventListener('touchmove', handleTouchMove as unknown as EventListener);
            window.removeEventListener('touchend', handleTouchEnd as EventListener);
        };
    }, [mediaFullyExpanded, touchStartY]); // Removed scrollProgress dependency to prevent loop

    useEffect(() => {
        const checkIfMobile = (): void => {
            setIsMobileState(window.innerWidth < 768);
        };

        checkIfMobile();
        window.addEventListener('resize', checkIfMobile);

        return () => window.removeEventListener('resize', checkIfMobile);
    }, []);

    const mediaWidth = 400 + scrollProgress * (isMobileState ? 650 : 1550);
    const mediaHeight = 500 + scrollProgress * (isMobileState ? 200 : 580);
    const textTranslateX = scrollProgress * (isMobileState ? 180 : 150);

    const firstWord = title ? title.split(' ')[0] : '';
    const restOfTitle = title ? title.split(' ').slice(1).join(' ') : '';

    return (
        <div
            ref={sectionRef}
            className='transition-colors duration-700 ease-in-out overflow-x-hidden'
        >
            <section className='relative flex flex-col items-center justify-start min-h-[100dvh]'>
                <div className='relative w-full flex flex-col items-center min-h-[100dvh]'>
                    <motion.div
                        className='absolute inset-0 z-0 h-full'
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 - scrollProgress }}
                        transition={{ duration: 0.1 }}
                    >
                        <Image
                            src={bgImageSrc}
                            alt='Background'
                            width={1920}
                            height={1080}
                            className='w-screen h-screen'
                            style={{
                                objectFit: 'cover',
                                objectPosition: 'center',
                            }}
                            priority
                        />
                        {/* Glassmorphism Overlay */}
                        <div className='absolute inset-0 bg-black/10 backdrop-blur-sm' />
                        <div className='absolute inset-0 bg-gradient-to-b from-transparent via-black/20 to-black/60' />
                    </motion.div>

                    <div className='container mx-auto flex flex-col items-center justify-start relative z-10'>
                        <div className='flex flex-col items-center justify-center w-full h-[100dvh] relative pointer-events-none'>
                            {/* Stacked Title Text - Centered over Card - SINGLE SOURCE OF TRUTH */}
                            <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 z-40 flex flex-col items-center justify-center text-center pointer-events-none w-full">
                                {/* Top Line: SeismoAI - Moves Left on Scroll */}
                                <motion.h2
                                    className='text-5xl md:text-7xl lg:text-9xl font-bold text-white tracking-tighter mb-4 drop-shadow-lg'
                                    style={{
                                        x: -scrollProgress * 400, // Move Left
                                        opacity: 1 - scrollProgress * 1.5,
                                    }}
                                >
                                    {firstWord}
                                </motion.h2>

                                {/* Bottom Line: Predict Tomorrow - Moves Right on Scroll */}
                                <motion.h2
                                    className='text-5xl md:text-7xl lg:text-9xl font-bold text-white tracking-tighter drop-shadow-lg'
                                    style={{
                                        x: scrollProgress * 400, // Move Right
                                        opacity: 1 - scrollProgress * 1.5,
                                    }}
                                >
                                    {restOfTitle}
                                </motion.h2>
                            </div>

                            <div
                                className='absolute z-20 top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 transition-none rounded-3xl overflow-hidden'
                                style={{
                                    width: `${mediaWidth}px`,
                                    height: `${mediaHeight}px`,
                                    maxWidth: '90vw',
                                    maxHeight: '90vh',
                                    boxShadow: '0px 20px 50px -10px rgba(0, 0, 0, 0.5)',
                                    willChange: 'width, height'
                                }}
                            >
                                {mediaType === 'video' ? (
                                    mediaSrc.includes('youtube.com') ? (
                                        <div className='relative w-full h-full pointer-events-none'>
                                            <iframe
                                                width='100%'
                                                height='100%'
                                                src={
                                                    mediaSrc.includes('embed')
                                                        ? mediaSrc +
                                                        (mediaSrc.includes('?') ? '&' : '?') +
                                                        'autoplay=1&mute=1&loop=1&controls=0&showinfo=0&rel=0&disablekb=1&modestbranding=1'
                                                        : mediaSrc.replace('watch?v=', 'embed/') +
                                                        '?autoplay=1&mute=1&loop=1&controls=0&showinfo=0&rel=0&disablekb=1&modestbranding=1&playlist=' +
                                                        mediaSrc.split('v=')[1]
                                                }
                                                className='w-full h-full rounded-3xl'
                                                frameBorder='0'
                                                allow='accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture'
                                                allowFullScreen
                                            />
                                            <div
                                                className='absolute inset-0 z-10'
                                                style={{ pointerEvents: 'none' }}
                                            ></div>

                                            <motion.div
                                                className='absolute inset-0 bg-black/10 rounded-3xl'
                                                initial={{ opacity: 0.3 }}
                                                animate={{ opacity: 0.1 - scrollProgress * 0.3 }}
                                                transition={{ duration: 0.2 }}
                                            />
                                        </div>
                                    ) : (
                                        <div className='relative w-full h-full pointer-events-none'>
                                            <video
                                                src={mediaSrc}
                                                poster={posterSrc}
                                                autoPlay
                                                muted
                                                loop
                                                playsInline
                                                preload='auto'
                                                className='w-full h-full object-cover rounded-3xl'
                                                controls={false}
                                                disablePictureInPicture
                                                disableRemotePlayback
                                            />
                                            <div
                                                className='absolute inset-0 z-10'
                                                style={{ pointerEvents: 'none' }}
                                            ></div>

                                            <motion.div
                                                className='absolute inset-0 bg-black/10 rounded-3xl'
                                                initial={{ opacity: 0.3 }}
                                                animate={{ opacity: 0.1 - scrollProgress * 0.3 }}
                                                transition={{ duration: 0.2 }}
                                            />
                                        </div>
                                    )
                                ) : (
                                    <div className='relative w-full h-full'>
                                        <Image
                                            src={mediaSrc}
                                            alt={title || 'Media content'}
                                            width={1280}
                                            height={720}
                                            className='w-full h-full object-cover rounded-3xl'
                                        />

                                        <motion.div
                                            className='absolute inset-0 bg-black/20 rounded-3xl'
                                            initial={{ opacity: 0.3 }}
                                            animate={{ opacity: 0.1 - scrollProgress * 0.3 }}
                                            transition={{ duration: 0.2 }}
                                        />
                                    </div>
                                )}
                            </div>

                            {/* Bottom Text - Scroll Indicator */}
                            <div className='absolute bottom-10 left-0 w-full flex flex-col items-center justify-center z-20 pointer-events-auto'>
                                <motion.div
                                    initial={{ opacity: 1, y: 0 }}
                                    animate={{ opacity: 1 - scrollProgress * 2, y: scrollProgress * 20 }}
                                    className="flex flex-col items-center gap-2"
                                >
                                    {date && (
                                        <p className='text-xl md:text-2xl text-white/80 font-medium tracking-wide'>
                                            {date}
                                        </p>
                                    )}
                                    {scrollToExpand && (
                                        <p className='text-sm text-white/60 uppercase tracking-widest mt-2'>
                                            {scrollToExpand}
                                        </p>
                                    )}
                                </motion.div>
                            </div>
                        </div>

                        <motion.section
                            className='flex flex-col w-full px-8 py-10 md:px-16 lg:py-20'
                            initial={{ opacity: 0 }}
                            animate={{ opacity: showContent ? 1 : 0 }}
                            transition={{ duration: 0.7 }}
                        >
                            {children}
                        </motion.section>
                    </div>
                </div>
            </section>
        </div>
    );
};

export default ScrollExpandMedia;
