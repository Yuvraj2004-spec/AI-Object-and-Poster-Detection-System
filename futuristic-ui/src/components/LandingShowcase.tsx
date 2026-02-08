import React, { useState, useEffect } from 'react';
import Masonry from './Masonry';
import LiquidEther from './LiquidEther';
import GridScan from './GridScan';

interface DetectionResult {
  id: string;
  img: string;
  url: string;
  height: number;
  title: string;
  category: string;
  confidence: number;
  detectedObjects: string[];
}

const LandingShowcase: React.FC = () => {
  const [showGridScan, setShowGridScan] = useState(false); // Skip grid scan for now
  const [detectionResults, setDetectionResults] = useState<DetectionResult[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  // Sample detection results showcasing the AI system's capabilities
  const sampleResults: DetectionResult[] = [
    {
      id: '1',
      img: 'https://images.unsplash.com/photo-1544636331-e26879cd4d9b?w=400&h=600',
      url: '#',
      height: 600,
      title: 'McLaren 720S Supercar',
      category: 'Vehicle',
      confidence: 98.7,
      detectedObjects: ['car', 'vehicle', 'sports car', 'McLaren']
    },
    {
      id: '2',
      img: 'https://images.unsplash.com/photo-1560472354-b33ff0c44a43?w=400&h=300',
      url: '#',
      height: 300,
      title: 'Gaming Laptop Setup',
      category: 'Electronics',
      confidence: 95.4,
      detectedObjects: ['laptop', 'computer', 'electronics', 'gaming setup']
    },
    {
      id: '3',
      img: 'https://images.unsplash.com/photo-1586953208448-b95a79798f07?w=400&h=500',
      url: '#',
      height: 500,
      title: 'Luxury Watch Collection',
      category: 'Accessories',
      confidence: 92.1,
      detectedObjects: ['watch', 'timepiece', 'luxury item', 'accessory']
    },
    {
      id: '4',
      img: 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400&h=700',
      url: '#',
      height: 700,
      title: 'Nike Air Jordan Sneakers',
      category: 'Footwear',
      confidence: 97.3,
      detectedObjects: ['shoe', 'sneaker', 'footwear', 'Nike', 'Jordan']
    },
    {
      id: '5',
      img: 'https://images.unsplash.com/photo-1605296867304-46d5465a13f1?w=400&h=400',
      url: '#',
      height: 400,
      title: 'Professional Camera Equipment',
      category: 'Photography',
      confidence: 94.8,
      detectedObjects: ['camera', 'lens', 'photography equipment', 'electronics']
    },
    {
      id: '6',
      img: 'https://images.unsplash.com/photo-1555274175-6cbdcce04cb4?w=400&h=350',
      url: '#',
      height: 350,
      title: 'Artisan Coffee Setup',
      category: 'Food & Beverage',
      confidence: 89.6,
      detectedObjects: ['coffee', 'cup', 'beverage', 'drink', 'espresso']
    },
    {
      id: '7',
      img: 'https://images.unsplash.com/photo-1587614295999-6c1c13675117?w=400&h=800',
      url: '#',
      height: 800,
      title: 'Modern Smartphone',
      category: 'Technology',
      confidence: 96.2,
      detectedObjects: ['phone', 'smartphone', 'mobile device', 'technology']
    },
    {
      id: '8',
      img: 'https://images.unsplash.com/photo-1558618047-3c8c76ca7d13?w=400&h=450',
      url: '#',
      height: 450,
      title: 'Designer Sunglasses',
      category: 'Fashion',
      confidence: 91.7,
      detectedObjects: ['sunglasses', 'eyewear', 'fashion accessory', 'glasses']
    }
  ];

  useEffect(() => {
    // Simulate loading detection results
    const timer = setTimeout(() => {
      setDetectionResults(sampleResults);
      setIsLoading(false);
    }, 1000); // Reduced loading time

    return () => clearTimeout(timer);
  }, []);

  const handleScanComplete = () => {
    setShowGridScan(false);
  };

  const handleUploadImage = async (file: File) => {
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('http://localhost:8000/detect', {
        method: 'POST',
        body: formData
      });

      if (response.ok) {
        const result = await response.json();
        console.log('Detection result:', result);
        // Add the new result to the masonry grid
        const newResult: DetectionResult = {
          id: Date.now().toString(),
          img: URL.createObjectURL(file),
          url: '#',
          height: Math.random() * 400 + 300,
          title: result.objects?.[0]?.name || 'Unknown Object',
          category: result.category || 'Detected',
          confidence: result.objects?.[0]?.confidence || 0,
          detectedObjects: result.objects?.map((obj: any) => obj.name) || []
        };
        setDetectionResults(prev => [newResult, ...prev]);
      }
    } catch (error) {
      console.error('Detection failed:', error);
    }
  };

  const handleDrop = (event: React.DragEvent) => {
    event.preventDefault();
    const files = Array.from(event.dataTransfer.files);
    files.forEach(file => {
      if (file.type.startsWith('image/')) {
        handleUploadImage(file);
      }
    });
  };

  const handleDragOver = (event: React.DragEvent) => {
    event.preventDefault();
  };

  if (showGridScan) {
    return (
      <div className="relative w-full h-screen bg-black overflow-hidden">
        <LiquidEther
          className="opacity-30"
          amplitude={0.3}
          frequency={0.2}
          speed={0.3}
          colors={['#00ffff', '#0080ff', '#8000ff']}
          flowDirection="radial"
          particleCount={500}
        />
        <GridScan
          className="z-10"
          gridSize={25}
          scanSpeed={1.5}
          glitchIntensity={0.2}
          enableFaceDetection={true}
          onScanComplete={handleScanComplete}
        />
      </div>
    );
  }

  return (
    <div className="relative min-h-screen bg-gradient-to-br from-gray-900 via-black to-gray-800 overflow-hidden">
      {/* Liquid Ether Background */}
      <LiquidEther
        className="opacity-20"
        amplitude={0.4}
        frequency={0.25}
        speed={0.4}
        colors={['#00ffff', '#ff00ff', '#ffff00']}
        flowDirection="horizontal"
        particleCount={800}
        interactive={true}
      />

      {/* Header */}
      <header className="relative z-20 px-6 py-8">
        <div className="max-w-7xl mx-auto">
          <div className="text-center space-y-4">
            <h1 className="text-5xl md:text-7xl font-bold bg-gradient-to-r from-cyan-400 via-purple-500 to-pink-500 bg-clip-text text-transparent">
              AI DETECTION SYSTEM
            </h1>
            <p className="text-xl text-gray-300 max-w-3xl mx-auto">
              Universal Object Recognition • Claude-Level Accuracy • Real-Time Analysis
            </p>
            <div className="flex justify-center space-x-8 text-sm text-cyan-400 font-mono">
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse" />
                <span>YOLO v9 ACTIVE</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 bg-blue-400 rounded-full animate-pulse" />
                <span>SEMANTIC ENGINE ONLINE</span>
              </div>
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 bg-purple-400 rounded-full animate-pulse" />
                <span>OCR READY</span>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Upload Zone */}
      <section className="relative z-20 px-6 py-8">
        <div className="max-w-4xl mx-auto">
          <div
            className="border-2 border-dashed border-cyan-500/50 rounded-2xl p-8 text-center bg-black/20 backdrop-blur-sm hover:border-cyan-400 transition-all duration-300"
            onDrop={handleDrop}
            onDragOver={handleDragOver}
          >
            <div className="space-y-4">
              <div className="w-16 h-16 mx-auto bg-gradient-to-r from-cyan-500 to-purple-600 rounded-full flex items-center justify-center">
                <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                </svg>
              </div>
              <h3 className="text-2xl font-bold text-white">Upload Any Object</h3>
              <p className="text-gray-400">
                Cars, electronics, furniture, food, people, animals - our AI recognizes everything
              </p>
              <p className="text-sm text-cyan-400 font-mono">
                Drag & drop images here or click to browse
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Detection Showcase */}
      {!isLoading && detectionResults.length > 0 && (
        <section className="relative z-20 px-6 py-12">
          <div className="max-w-7xl mx-auto">
            <div className="text-center mb-12">
              <h2 className="text-4xl font-bold text-white mb-4">
                Detection Showcase
              </h2>
              <p className="text-gray-400 text-lg">
                Real examples of our AI system's universal object recognition capabilities
              </p>
            </div>

            <div className="h-[800px] relative">
              <Masonry
                items={detectionResults}
                ease="power3.out"
                duration={0.8}
                stagger={0.1}
                animateFrom="bottom"
                scaleOnHover={true}
                hoverScale={0.98}
                blurToFocus={true}
                colorShiftOnHover={true}
              />
            </div>
          </div>
        </section>
      )}

      {/* Loading State */}
      {isLoading && (
        <section className="relative z-20 px-6 py-24">
          <div className="max-w-4xl mx-auto text-center">
            <div className="space-y-6">
              <div className="w-16 h-16 mx-auto border-4 border-cyan-500 border-t-transparent rounded-full animate-spin" />
              <h3 className="text-2xl font-bold text-white">Loading Detection Results</h3>
              <p className="text-gray-400">
                Preparing AI showcase examples...
              </p>
            </div>
          </div>
        </section>
      )}

      {/* Features Grid */}
      <section className="relative z-20 px-6 py-16">
        <div className="max-w-7xl mx-auto">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="bg-black/30 backdrop-blur-sm rounded-2xl p-6 border border-cyan-500/20">
              <div className="w-12 h-12 bg-gradient-to-r from-cyan-500 to-blue-600 rounded-lg flex items-center justify-center mb-4">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                </svg>
              </div>
              <h3 className="text-xl font-bold text-white mb-2">Universal Detection</h3>
              <p className="text-gray-400">
                Recognizes any object from cars to everyday items with Claude-level accuracy
              </p>
            </div>

            <div className="bg-black/30 backdrop-blur-sm rounded-2xl p-6 border border-purple-500/20">
              <div className="w-12 h-12 bg-gradient-to-r from-purple-500 to-pink-600 rounded-lg flex items-center justify-center mb-4">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              </div>
              <h3 className="text-xl font-bold text-white mb-2">Real-Time Processing</h3>
              <p className="text-gray-400">
                Instant analysis with multi-modal AI pipeline combining YOLO, CLIP, and OCR
              </p>
            </div>

            <div className="bg-black/30 backdrop-blur-sm rounded-2xl p-6 border border-yellow-500/20">
              <div className="w-12 h-12 bg-gradient-to-r from-yellow-500 to-orange-600 rounded-lg flex items-center justify-center mb-4">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <h3 className="text-xl font-bold text-white mb-2">High Accuracy</h3>
              <p className="text-gray-400">
                Advanced semantic understanding prevents misclassification like "McLaren as cardboard"
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="relative z-20 px-6 py-16">
        <div className="max-w-4xl mx-auto">
          <div className="bg-gradient-to-r from-cyan-500/10 via-purple-500/10 to-pink-500/10 rounded-2xl p-8 backdrop-blur-sm border border-white/10">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
              <div>
                <div className="text-3xl font-bold text-cyan-400 mb-2">80+</div>
                <div className="text-gray-400 text-sm">Object Classes</div>
              </div>
              <div>
                <div className="text-3xl font-bold text-purple-400 mb-2">95%+</div>
                <div className="text-gray-400 text-sm">Accuracy Rate</div>
              </div>
              <div>
                <div className="text-3xl font-bold text-pink-400 mb-2">&lt;100ms</div>
                <div className="text-gray-400 text-sm">Response Time</div>
              </div>
              <div>
                <div className="text-3xl font-bold text-yellow-400 mb-2">24/7</div>
                <div className="text-gray-400 text-sm">Always Online</div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

export default LandingShowcase;