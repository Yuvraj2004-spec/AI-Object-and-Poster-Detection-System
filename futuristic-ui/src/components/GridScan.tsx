import React, { useEffect, useRef, useState, useCallback } from 'react';
import { gsap } from 'gsap';

interface GridScanProps {
  className?: string;
  gridSize?: number;
  scanSpeed?: number;
  glitchIntensity?: number;
  enableFaceDetection?: boolean;
  onScanComplete?: () => void;
  colors?: {
    primary: string;
    secondary: string;
    accent: string;
    warning: string;
  };
}

interface ScanLine {
  id: string;
  x: number;
  y: number;
  width: number;
  height: number;
  opacity: number;
  delay: number;
}

interface GridCell {
  id: string;
  x: number;
  y: number;
  size: number;
  activated: boolean;
  type: 'normal' | 'target' | 'anomaly';
}

const GridScan: React.FC<GridScanProps> = ({
  className = '',
  gridSize = 20,
  scanSpeed = 2,
  glitchIntensity = 0.3,
  enableFaceDetection = true,
  onScanComplete,
  colors = {
    primary: '#00ffff',
    secondary: '#ff00ff',
    accent: '#ffff00',
    warning: '#ff0040'
  }
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [isScanning, setIsScanning] = useState(false);
  const [scanProgress, setScanProgress] = useState(0);
  const [faceDetected, setFaceDetected] = useState(false);
  const [gridCells, setGridCells] = useState<GridCell[]>([]);
  const [scanLines, setScanLines] = useState<ScanLine[]>([]);
  const scanTimelineRef = useRef<GSAPTimeline>();
  const glitchRef = useRef<number>();

  // Initialize grid cells
  useEffect(() => {
    if (!containerRef.current) return;

    const container = containerRef.current;
    const { clientWidth: width, clientHeight: height } = container;
    const cellSize = Math.min(width, height) / gridSize;
    const cols = Math.ceil(width / cellSize);
    const rows = Math.ceil(height / cellSize);

    const cells: GridCell[] = [];
    for (let row = 0; row < rows; row++) {
      for (let col = 0; col < cols; col++) {
        cells.push({
          id: `cell-${row}-${col}`,
          x: col * cellSize,
          y: row * cellSize,
          size: cellSize,
          activated: false,
          type: Math.random() < 0.02 ? 'anomaly' : 'normal'
        });
      }
    }
    
    setGridCells(cells);
  }, [gridSize]);

  // Face detection setup
  useEffect(() => {
    if (!enableFaceDetection) return;

    let faceDetectionModel: any = null;

    const setupFaceDetection = async () => {
      try {
        // Dynamically import face-api.js to avoid SSR issues
        const faceapi = await import('face-api.js');
        
        // Load models
        await faceapi.nets.tinyFaceDetector.loadFromUri('/models');
        faceDetectionModel = faceapi;

        // Setup camera
        const stream = await navigator.mediaDevices.getUserMedia({ 
          video: { width: 640, height: 480 } 
        });
        
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          videoRef.current.play();
        }
      } catch (error) {
        console.warn('Face detection setup failed:', error);
      }
    };

    setupFaceDetection();

    return () => {
      if (videoRef.current?.srcObject) {
        const stream = videoRef.current.srcObject as MediaStream;
        stream.getTracks().forEach(track => track.stop());
      }
    };
  }, [enableFaceDetection]);

  // Face detection loop
  useEffect(() => {
    if (!enableFaceDetection || !videoRef.current) return;

    let animationFrame: number;
    let faceapi: any;

    const detectFaces = async () => {
      if (!faceapi) {
        faceapi = await import('face-api.js');
      }

      if (videoRef.current && canvasRef.current) {
        const video = videoRef.current;
        const canvas = canvasRef.current;
        const ctx = canvas.getContext('2d');

        if (ctx && video.readyState === 4) {
          canvas.width = video.videoWidth;
          canvas.height = video.videoHeight;

          const detections = await faceapi.detectAllFaces(
            video,
            new faceapi.TinyFaceDetectorOptions()
          );

          ctx.clearRect(0, 0, canvas.width, canvas.height);
          
          if (detections.length > 0) {
            setFaceDetected(true);
            
            // Draw face detection overlay
            detections.forEach((detection: any) => {
              const { x, y, width, height } = detection.box;
              
              ctx.strokeStyle = colors.accent;
              ctx.lineWidth = 2;
              ctx.strokeRect(x, y, width, height);
              
              // Add corner brackets
              const cornerSize = 20;
              ctx.strokeStyle = colors.primary;
              ctx.lineWidth = 3;
              
              // Top-left
              ctx.beginPath();
              ctx.moveTo(x, y + cornerSize);
              ctx.lineTo(x, y);
              ctx.lineTo(x + cornerSize, y);
              ctx.stroke();
              
              // Top-right
              ctx.beginPath();
              ctx.moveTo(x + width - cornerSize, y);
              ctx.lineTo(x + width, y);
              ctx.lineTo(x + width, y + cornerSize);
              ctx.stroke();
              
              // Bottom-left
              ctx.beginPath();
              ctx.moveTo(x, y + height - cornerSize);
              ctx.lineTo(x, y + height);
              ctx.lineTo(x + cornerSize, y + height);
              ctx.stroke();
              
              // Bottom-right
              ctx.beginPath();
              ctx.moveTo(x + width - cornerSize, y + height);
              ctx.lineTo(x + width, y + height);
              ctx.lineTo(x + width, y + height - cornerSize);
              ctx.stroke();
            });
          } else {
            setFaceDetected(false);
          }
        }
      }

      animationFrame = requestAnimationFrame(detectFaces);
    };

    detectFaces();

    return () => {
      if (animationFrame) {
        cancelAnimationFrame(animationFrame);
      }
    };
  }, [enableFaceDetection, colors]);

  // Glitch effect
  const applyGlitchEffect = useCallback(() => {
    if (!containerRef.current || glitchIntensity === 0) return;

    const container = containerRef.current;
    const glitchDuration = 0.1;
    const glitchInterval = 2000 + Math.random() * 3000;

    const glitch = () => {
      if (Math.random() < glitchIntensity) {
        gsap.set(container, {
          filter: `hue-rotate(${Math.random() * 360}deg) saturate(${1 + Math.random() * 2})`,
          x: (Math.random() - 0.5) * 10,
          y: (Math.random() - 0.5) * 5
        });

        gsap.to(container, {
          filter: 'none',
          x: 0,
          y: 0,
          duration: glitchDuration,
          ease: 'power2.out'
        });
      }
    };

    glitch();
    glitchRef.current = window.setInterval(glitch, glitchInterval);
  }, [glitchIntensity]);

  // Start scan animation
  const startScan = useCallback(() => {
    if (isScanning || !containerRef.current) return;

    setIsScanning(true);
    setScanProgress(0);

    const container = containerRef.current;
    const { clientWidth: width, clientHeight: height } = container;

    // Create scan lines
    const lines: ScanLine[] = [];
    for (let i = 0; i < 5; i++) {
      lines.push({
        id: `line-${i}`,
        x: 0,
        y: (height / 5) * i,
        width: width,
        height: 2,
        opacity: 0.8,
        delay: i * 0.2
      });
    }
    setScanLines(lines);

    // GSAP Timeline for scan animation
    const tl = gsap.timeline({
      onUpdate: () => {
        setScanProgress(tl.progress() * 100);
      },
      onComplete: () => {
        setIsScanning(false);
        if (onScanComplete) onScanComplete();
      }
    });

    // Animate scan lines
    lines.forEach((line, index) => {
      tl.fromTo(
        `[data-scan-line="${line.id}"]`,
        {
          scaleX: 0,
          opacity: 0
        },
        {
          scaleX: 1,
          opacity: line.opacity,
          duration: 0.5,
          ease: 'power2.out'
        },
        line.delay
      )
      .to(
        `[data-scan-line="${line.id}"]`,
        {
          scaleX: 0,
          opacity: 0,
          duration: 0.3,
          ease: 'power2.in'
        },
        `+=${scanSpeed}`
      );
    });

    // Animate grid cells
    gridCells.forEach((cell, index) => {
      const activationDelay = (index % gridSize) * 0.05;
      tl.to(
        `[data-grid-cell="${cell.id}"]`,
        {
          opacity: cell.type === 'anomaly' ? 0.8 : 0.3,
          scale: 1.1,
          duration: 0.2,
          ease: 'power2.out'
        },
        activationDelay
      )
      .to(
        `[data-grid-cell="${cell.id}"]`,
        {
          opacity: cell.type === 'anomaly' ? 0.4 : 0.1,
          scale: 1,
          duration: 0.3,
          ease: 'power2.in'
        },
        `+=${scanSpeed * 0.5}`
      );
    });

    scanTimelineRef.current = tl;
    applyGlitchEffect();
  }, [isScanning, gridCells, scanSpeed, gridSize, onScanComplete, applyGlitchEffect]);

  // Cleanup
  useEffect(() => {
    return () => {
      if (scanTimelineRef.current) {
        scanTimelineRef.current.kill();
      }
      if (glitchRef.current) {
        clearInterval(glitchRef.current);
      }
    };
  }, []);

  return (
    <div
      ref={containerRef}
      className={`relative w-full h-full overflow-hidden ${className}`}
      style={{ background: 'radial-gradient(circle, rgba(0,0,0,0.9) 0%, rgba(0,0,0,0.95) 100%)' }}
    >
      {/* Grid Pattern */}
      <div className="absolute inset-0">
        {gridCells.map((cell) => (
          <div
            key={cell.id}
            data-grid-cell={cell.id}
            className={`absolute border transition-all duration-300 ${
              cell.type === 'anomaly' ? 'border-red-500' : 'border-cyan-500/20'
            }`}
            style={{
              left: cell.x,
              top: cell.y,
              width: cell.size,
              height: cell.size,
              opacity: 0.1
            }}
          >
            {cell.type === 'anomaly' && (
              <div className="absolute inset-0 bg-red-500/20 animate-pulse" />
            )}
          </div>
        ))}
      </div>

      {/* Scan Lines */}
      {scanLines.map((line) => (
        <div
          key={line.id}
          data-scan-line={line.id}
          className="absolute bg-gradient-to-r from-transparent via-cyan-400 to-transparent"
          style={{
            left: line.x,
            top: line.y,
            width: line.width,
            height: line.height,
            opacity: 0,
            boxShadow: `0 0 10px ${colors.primary}`
          }}
        />
      ))}

      {/* Face Detection Video */}
      {enableFaceDetection && (
        <div className="absolute top-4 right-4 w-48 h-36 border border-cyan-500/50 rounded overflow-hidden">
          <video
            ref={videoRef}
            className="w-full h-full object-cover"
            autoPlay
            muted
            playsInline
          />
          <canvas
            ref={canvasRef}
            className="absolute inset-0 w-full h-full"
          />
        </div>
      )}

      {/* Scan Status */}
      <div className="absolute top-4 left-4 space-y-2">
        <div className="flex items-center space-x-2 text-cyan-400 font-mono text-sm">
          <div className={`w-2 h-2 rounded-full ${isScanning ? 'bg-green-400 animate-pulse' : 'bg-gray-500'}`} />
          <span>GRID SCAN {isScanning ? 'ACTIVE' : 'STANDBY'}</span>
        </div>
        
        {enableFaceDetection && (
          <div className="flex items-center space-x-2 text-cyan-400 font-mono text-sm">
            <div className={`w-2 h-2 rounded-full ${faceDetected ? 'bg-yellow-400' : 'bg-gray-500'}`} />
            <span>BIOMETRIC {faceDetected ? 'DETECTED' : 'SCANNING'}</span>
          </div>
        )}

        {isScanning && (
          <div className="w-48 h-1 bg-gray-700 rounded overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-cyan-400 to-blue-500 transition-all duration-300"
              style={{ width: `${scanProgress}%` }}
            />
          </div>
        )}
      </div>

      {/* Start Scan Button */}
      {!isScanning && (
        <div className="absolute bottom-4 left-1/2 transform -translate-x-1/2">
          <button
            onClick={startScan}
            className="px-6 py-3 bg-gradient-to-r from-cyan-500 to-blue-600 text-white font-mono text-sm rounded border border-cyan-400 hover:shadow-lg hover:shadow-cyan-400/50 transition-all duration-300"
          >
            INITIATE GRID SCAN
          </button>
        </div>
      )}

      {/* Corner Decorations */}
      <div className="absolute top-0 left-0 w-12 h-12 border-t-2 border-l-2 border-cyan-400" />
      <div className="absolute top-0 right-0 w-12 h-12 border-t-2 border-r-2 border-cyan-400" />
      <div className="absolute bottom-0 left-0 w-12 h-12 border-b-2 border-l-2 border-cyan-400" />
      <div className="absolute bottom-0 right-0 w-12 h-12 border-b-2 border-r-2 border-cyan-400" />
    </div>
  );
};

export default GridScan;