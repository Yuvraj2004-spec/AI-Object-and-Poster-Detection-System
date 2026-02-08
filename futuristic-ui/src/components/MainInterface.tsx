import { useRef, useState, useEffect } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { Points, PointMaterial } from '@react-three/drei'
import { motion, AnimatePresence } from 'framer-motion'
import { Camera, Upload, Activity, Scan } from 'lucide-react'
import * as THREE from 'three'
import DetectionFeed from './DetectionFeed'
import DetectionCards from './DetectionCards'

// Animated particle field background
function ParticleField() {
  const ref = useRef<THREE.Points>(null)
  const [sphere] = useState(() => {
    const positions = new Float32Array(2000 * 3)
    for (let i = 0; i < 2000 * 3; i += 3) {
      const radius = 5 + Math.random() * 5
      const theta = Math.random() * Math.PI * 2
      const phi = Math.acos(Math.random() * 2 - 1)
      
      positions[i] = radius * Math.sin(phi) * Math.cos(theta)
      positions[i + 1] = radius * Math.sin(phi) * Math.sin(theta)
      positions[i + 2] = radius * Math.cos(phi)
    }
    return positions
  })

  useFrame((state) => {
    if (ref.current) {
      ref.current.rotation.x = state.clock.getElapsedTime() * 0.05
      ref.current.rotation.y = state.clock.getElapsedTime() * 0.075
    }
  })

  return (
    <Points ref={ref} positions={sphere} stride={3}>
      <PointMaterial
        transparent
        color="#00ffff"
        size={0.02}
        sizeAttenuation={true}
        depthWrite={false}
        opacity={0.6}
      />
    </Points>
  )
}

// Energy field effect
function EnergyField() {
  const ref = useRef<THREE.Mesh>(null)
  
  useFrame((state) => {
    if (ref.current) {
      ref.current.rotation.z = state.clock.getElapsedTime() * 0.3
      ref.current.material.opacity = 0.1 + Math.sin(state.clock.getElapsedTime()) * 0.05
    }
  })

  return (
    <mesh ref={ref} position={[0, 0, -5]}>
      <torusGeometry args={[3, 0.1, 16, 100]} />
      <meshBasicMaterial color="#ff00ff" transparent opacity={0.15} />
    </mesh>
  )
}

interface Detection {
  id: string
  class_name: string
  confidence: number
  bbox: number[]
  color?: string
  brand?: string
  material?: string
  shape?: string
}

const MainInterface = () => {
  const [detections, setDetections] = useState<Detection[]>([])
  const [isScanning, setIsScanning] = useState(false)
  const [activeMode, setActiveMode] = useState<'upload' | 'camera' | null>(null)
  const [videoStream, setVideoStream] = useState<MediaStream | null>(null)
  const videoRef = useRef<HTMLVideoElement>(null)

  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
        video: { width: 1280, height: 720 } 
      })
      setVideoStream(stream)
      setActiveMode('camera')
      if (videoRef.current) {
        videoRef.current.srcObject = stream
      }
    } catch (error) {
      console.error('Camera access denied:', error)
    }
  }

  const stopCamera = () => {
    if (videoStream) {
      videoStream.getTracks().forEach(track => track.stop())
      setVideoStream(null)
    }
    setActiveMode(null)
  }

  const handleScan = async () => {
    setIsScanning(true)
    
    // Simulate detection API call
    setTimeout(() => {
      const mockDetections: Detection[] = [
        {
          id: '1',
          class_name: 'laptop',
          confidence: 0.95,
          bbox: [100, 100, 400, 300],
          color: 'silver',
          brand: 'Apple',
          material: 'aluminum',
          shape: 'rectangular'
        },
        {
          id: '2',
          class_name: 'cell_phone',
          confidence: 0.92,
          bbox: [500, 200, 600, 400],
          color: 'black',
          brand: 'Samsung',
          material: 'glass',
          shape: 'rectangular'
        }
      ]
      setDetections(mockDetections)
      setIsScanning(false)
    }, 2000)
  }

  useEffect(() => {
    return () => {
      if (videoStream) {
        videoStream.getTracks().forEach(track => track.stop())
      }
    }
  }, [videoStream])

  return (
    <div className="relative w-full h-screen overflow-hidden bg-black">
      {/* 3D Background */}
      <div className="absolute inset-0">
        <Canvas camera={{ position: [0, 0, 5], fov: 75 }}>
          <ambientLight intensity={0.5} />
          <pointLight position={[10, 10, 10]} color="#00ffff" intensity={0.8} />
          <pointLight position={[-10, -10, -10]} color="#ff00ff" intensity={0.8} />
          <ParticleField />
          <EnergyField />
        </Canvas>
      </div>

      {/* Main UI Layer */}
      <div className="relative z-10 w-full h-full p-8 flex flex-col">
        {/* Header */}
        <motion.header
          className="flex items-center justify-between mb-8"
          initial={{ opacity: 0, y: -50 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 1, delay: 0.2 }}
        >
          <div>
            <h1 className="text-4xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-neon-cyan to-neon-magenta neon-glow">
              OBJECTVERSE
            </h1>
            <p className="text-sm text-gray-400 mt-1 tracking-wider">
              AI-Powered Vision Intelligence System
            </p>
          </div>
          
          <div className="flex items-center gap-4">
            <motion.div 
              className="flex items-center gap-2 glass px-4 py-2 rounded-full"
              animate={{ opacity: [0.7, 1, 0.7] }}
              transition={{ duration: 2, repeat: Infinity }}
            >
              <Activity className="w-4 h-4 text-neon-cyan" />
              <span className="text-neon-cyan text-sm font-mono">ONLINE</span>
            </motion.div>
          </div>
        </motion.header>

        {/* Main Content Area */}
        <div className="flex-1 flex gap-6">
          {/* Detection Feed Panel */}
          <motion.div
            className="flex-1 flex flex-col"
            initial={{ opacity: 0, x: -50 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 1, delay: 0.4 }}
          >
            <div className="glass rounded-3xl p-6 flex-1 flex flex-col relative overflow-hidden">
              {/* Scan line effect when scanning */}
              {isScanning && <div className="scan-line" />}
              
              {/* Glowing border animation */}
              <motion.div
                className="absolute inset-0 rounded-3xl"
                animate={{
                  boxShadow: [
                    "inset 0 0 20px rgba(0, 255, 255, 0.3)",
                    "inset 0 0 40px rgba(0, 255, 255, 0.6), inset 0 0 60px rgba(255, 0, 255, 0.3)",
                    "inset 0 0 20px rgba(0, 255, 255, 0.3)",
                  ],
                }}
                transition={{ duration: 3, repeat: Infinity }}
              />

              <div className="relative z-10 flex-1 flex flex-col">
                <h2 className="text-xl font-semibold text-neon-cyan mb-4 flex items-center gap-2">
                  <Scan className="w-5 h-5" />
                  Detection Feed
                </h2>

                <DetectionFeed
                  videoRef={videoRef}
                  isActive={activeMode !== null}
                  detections={detections}
                />

                {/* Control buttons */}
                <div className="flex gap-4 mt-6">
                  <motion.button
                    className="flex-1 glass hover:bg-neon-cyan/10 px-6 py-3 rounded-xl font-semibold text-neon-cyan border border-neon-cyan/50 transition-all flex items-center justify-center gap-2"
                    whileHover={{ scale: 1.05, boxShadow: "0 0 20px rgba(0, 255, 255, 0.5)" }}
                    whileTap={{ scale: 0.95 }}
                    onClick={activeMode === 'camera' ? stopCamera : startCamera}
                  >
                    <Camera className="w-5 h-5" />
                    {activeMode === 'camera' ? 'Stop Camera' : 'Start Camera'}
                  </motion.button>

                  <motion.button
                    className="flex-1 glass hover:bg-neon-magenta/10 px-6 py-3 rounded-xl font-semibold text-neon-magenta border border-neon-magenta/50 transition-all flex items-center justify-center gap-2"
                    whileHover={{ scale: 1.05, boxShadow: "0 0 20px rgba(255, 0, 255, 0.5)" }}
                    whileTap={{ scale: 0.95 }}
                    onClick={() => document.getElementById('file-upload')?.click()}
                  >
                    <Upload className="w-5 h-5" />
                    Upload Image
                  </motion.button>
                  <input
                    id="file-upload"
                    type="file"
                    accept="image/*"
                    className="hidden"
                    onChange={(e) => {
                      if (e.target.files?.[0]) {
                        setActiveMode('upload')
                        handleScan()
                      }
                    }}
                  />

                  <motion.button
                    className="px-8 py-3 rounded-xl font-bold bg-gradient-to-r from-neon-cyan to-neon-magenta hover:shadow-2xl transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                    whileHover={{ scale: 1.05, boxShadow: "0 0 30px rgba(0, 255, 255, 0.8)" }}
                    whileTap={{ scale: 0.95 }}
                    onClick={handleScan}
                    disabled={isScanning || activeMode === null}
                  >
                    {isScanning ? 'SCANNING...' : 'ANALYZE'}
                  </motion.button>
                </div>
              </div>
            </div>
          </motion.div>

          {/* Detection Results Panel */}
          <motion.div
            className="w-96 flex flex-col"
            initial={{ opacity: 0, x: 50 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 1, delay: 0.6 }}
          >
            <div className="glass rounded-3xl p-6 flex-1 flex flex-col overflow-hidden">
              <h2 className="text-xl font-semibold text-neon-magenta mb-4 flex items-center gap-2">
                <Activity className="w-5 h-5" />
                Detected Objects
                {detections.length > 0 && (
                  <span className="ml-auto text-sm glass px-3 py-1 rounded-full">
                    {detections.length}
                  </span>
                )}
              </h2>

              <DetectionCards detections={detections} />
            </div>
          </motion.div>
        </div>
      </div>

      {/* Corner accents */}
      {['top-left', 'top-right', 'bottom-left', 'bottom-right'].map((corner) => (
        <motion.div
          key={corner}
          className={`absolute w-20 h-20 border-neon-cyan ${
            corner.includes('top') ? 'border-t-2' : 'border-b-2'
          } ${
            corner.includes('left') ? 'border-l-2' : 'border-r-2'
          } ${corner.replace('-', ' ')}`}
          initial={{ opacity: 0 }}
          animate={{ opacity: [0.3, 0.7, 0.3] }}
          transition={{ duration: 3, repeat: Infinity, delay: corner === 'top-left' ? 0 : 0.75 }}
          style={{
            [corner.split('-')[0]]: '2rem',
            [corner.split('-')[1]]: '2rem',
          }}
        />
      ))}
    </div>
  )
}

export default MainInterface
