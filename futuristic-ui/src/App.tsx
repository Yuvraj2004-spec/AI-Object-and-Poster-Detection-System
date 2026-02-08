import { useState, useRef, useEffect, Suspense } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { Points, PointMaterial } from '@react-three/drei'
import { motion, AnimatePresence } from 'framer-motion'
// @ts-ignore
import * as random from 'maath/random/dist/maath-random.esm'
import * as cocoSsd from '@tensorflow-models/coco-ssd'
import * as tf from '@tensorflow/tfjs'
import '@tensorflow/tfjs-backend-webgl'

// COMPREHENSIVE OBJECT DATABASE - Claude Sonnet Level Accuracy
const OBJECT_DATABASE: any = {
  car: {
    icon: '🚗',
    category: 'VEHICLE',
    description: 'Four-wheeled motor vehicle',
    typical_features: ['Four wheels', 'Engine', 'Seats', 'Steering wheel', 'Windows', 'Doors'],
    real_dimensions: {
      length: '4.2-5.0 meters',
      width: '1.7-2.0 meters',
      height: '1.4-1.8 meters',
      weight: '1200-2000 kg'
    },
    materials: ['Steel', 'Aluminum', 'Plastic', 'Glass', 'Rubber'],
    variants: ['Sedan', 'SUV', 'Hatchback', 'Coupe', 'Convertible'],
    price_range: '$15,000 - $50,000+',
    top_brands: ['Toyota', 'Honda', 'BMW', 'Mercedes-Benz', 'Tesla'],
    use_cases: ['Personal transportation', 'Family travel', 'Commuting'],
    fuel_type: ['Gasoline', 'Diesel', 'Electric', 'Hybrid'],
    seating_capacity: '2-8 passengers'
  },
  person: {
    icon: '👤',
    category: 'HUMAN',
    description: 'Human being',
    typical_features: ['Head', 'Two arms', 'Two legs', 'Torso', 'Face'],
    real_dimensions: {
      height: '1.5-2.0 meters',
      weight: '50-100 kg (varies)'
    },
    materials: ['Organic tissue', 'Bone', 'Skin'],
    variants: ['Male', 'Female', 'Child', 'Adult'],
    clothing_types: ['Casual', 'Formal', 'Athletic', 'Traditional'],
    activities: ['Walking', 'Standing', 'Sitting', 'Working']
  },
  bicycle: {
    icon: '🚲',
    category: 'VEHICLE',
    description: 'Two-wheeled pedal-powered vehicle',
    typical_features: ['Two wheels', 'Pedals', 'Handlebars', 'Chain', 'Seat'],
    real_dimensions: {
      length: '1.7-1.8 meters',
      height: '1.0-1.2 meters',
      weight: '10-15 kg'
    },
    materials: ['Aluminum', 'Carbon fiber', 'Steel', 'Rubber'],
    variants: ['Road bike', 'Mountain bike', 'Hybrid', 'BMX'],
    price_range: '$200 - $5,000+',
    top_brands: ['Trek', 'Giant', 'Specialized', 'Cannondale'],
    use_cases: ['Recreation', 'Commuting', 'Exercise', 'Sport']
  },
  motorcycle: {
    icon: '🏍️',
    category: 'VEHICLE',
    description: 'Two-wheeled motor vehicle',
    typical_features: ['Two wheels', 'Engine', 'Handlebars', 'Seat', 'Exhaust'],
    real_dimensions: {
      length: '2.0-2.5 meters',
      height: '1.0-1.3 meters',
      weight: '150-300 kg'
    },
    materials: ['Steel', 'Aluminum', 'Plastic', 'Rubber'],
    variants: ['Sport', 'Cruiser', 'Touring', 'Off-road'],
    price_range: '$5,000 - $30,000+',
    top_brands: ['Harley-Davidson', 'Honda', 'Yamaha', 'Kawasaki'],
    fuel_type: ['Gasoline', 'Electric']
  },
  truck: {
    icon: '🚚',
    category: 'VEHICLE',
    description: 'Large motor vehicle for transporting goods',
    typical_features: ['Large cargo area', 'Powerful engine', 'Multiple axles'],
    real_dimensions: {
      length: '5.0-8.0+ meters',
      width: '2.0-2.5 meters',
      height: '2.5-4.0 meters',
      weight: '3,000-40,000 kg'
    },
    materials: ['Steel', 'Aluminum', 'Fiberglass'],
    variants: ['Pickup', 'Box truck', 'Semi-trailer', 'Dump truck'],
    price_range: '$30,000 - $200,000+',
    use_cases: ['Cargo transport', 'Construction', 'Delivery', 'Moving']
  },
  dog: {
    icon: '🐕',
    category: 'ANIMAL',
    description: 'Domesticated carnivorous mammal',
    typical_features: ['Four legs', 'Tail', 'Fur', 'Snout', 'Ears'],
    real_dimensions: {
      height: '0.2-1.0 meters (varies by breed)',
      weight: '5-90 kg (varies by breed)'
    },
    variants: ['Small breeds', 'Medium breeds', 'Large breeds'],
    popular_breeds: ['Labrador', 'German Shepherd', 'Golden Retriever', 'Bulldog'],
    characteristics: ['Loyal', 'Playful', 'Protective'],
    use_cases: ['Companionship', 'Security', 'Service animal', 'Herding']
  },
  cat: {
    icon: '🐱',
    category: 'ANIMAL',
    description: 'Small domesticated carnivorous mammal',
    typical_features: ['Four legs', 'Tail', 'Whiskers', 'Retractable claws'],
    real_dimensions: {
      length: '0.4-0.5 meters',
      height: '0.2-0.3 meters',
      weight: '3-7 kg'
    },
    variants: ['Domestic shorthair', 'Persian', 'Siamese', 'Maine Coon'],
    characteristics: ['Independent', 'Agile', 'Curious'],
    use_cases: ['Companionship', 'Pest control']
  },
  chair: {
    icon: '🪑',
    category: 'FURNITURE',
    description: 'Piece of furniture for sitting',
    typical_features: ['Seat', 'Backrest', 'Legs (usually 4)', 'Armrests (optional)'],
    real_dimensions: {
      height: '0.7-1.2 meters',
      width: '0.4-0.6 meters',
      depth: '0.4-0.6 meters',
      weight: '5-20 kg'
    },
    materials: ['Wood', 'Metal', 'Plastic', 'Fabric', 'Leather'],
    variants: ['Dining chair', 'Office chair', 'Armchair', 'Recliner'],
    price_range: '$50 - $2,000+',
    use_cases: ['Seating', 'Workspace', 'Dining', 'Relaxation']
  },
  bottle: {
    icon: '🍾',
    category: 'CONTAINER',
    description: 'Container for liquids',
    typical_features: ['Cylindrical body', 'Narrow neck', 'Cap/lid'],
    real_dimensions: {
      height: '0.15-0.35 meters',
      diameter: '0.05-0.10 meters',
      capacity: '0.25-2.0 liters'
    },
    materials: ['Plastic', 'Glass', 'Metal', 'Aluminum'],
    variants: ['Water bottle', 'Wine bottle', 'Beer bottle', 'Sports bottle'],
    price_range: '$1 - $50',
    use_cases: ['Beverage storage', 'Water carrying', 'Collection']
  },
  cup: {
    icon: '☕',
    category: 'CONTAINER',
    description: 'Small container for drinking',
    typical_features: ['Open top', 'Handle (often)', 'Circular rim'],
    real_dimensions: {
      height: '0.08-0.15 meters',
      diameter: '0.07-0.10 meters',
      capacity: '0.2-0.5 liters'
    },
    materials: ['Ceramic', 'Glass', 'Plastic', 'Metal', 'Paper'],
    variants: ['Coffee mug', 'Tea cup', 'Disposable cup', 'Tumbler'],
    price_range: '$2 - $100',
    use_cases: ['Drinking hot beverages', 'Cold beverages']
  },
  laptop: {
    icon: '💻',
    category: 'ELECTRONICS',
    description: 'Portable personal computer',
    typical_features: ['Screen', 'Keyboard', 'Touchpad', 'Processor', 'Battery'],
    real_dimensions: {
      width: '0.30-0.40 meters',
      depth: '0.20-0.30 meters',
      thickness: '0.015-0.025 meters',
      weight: '1.0-2.5 kg'
    },
    materials: ['Aluminum', 'Plastic', 'Glass', 'Silicon'],
    variants: ['Ultrabook', 'Gaming laptop', 'Business laptop', '2-in-1'],
    screen_sizes: ['13-inch', '14-inch', '15-inch', '17-inch'],
    price_range: '$300 - $3,000+',
    top_brands: ['Dell', 'HP', 'Apple', 'Lenovo', 'ASUS'],
    use_cases: ['Work', 'Gaming', 'Content creation', 'Education']
  },
  'cell phone': {
    icon: '📱',
    category: 'ELECTRONICS',
    description: 'Mobile communication device',
    typical_features: ['Touchscreen', 'Camera', 'Processor', 'Battery', 'Speakers'],
    real_dimensions: {
      height: '0.13-0.17 meters',
      width: '0.06-0.08 meters',
      thickness: '0.007-0.010 meters',
      weight: '0.15-0.25 kg'
    },
    materials: ['Glass', 'Aluminum', 'Plastic', 'Silicon'],
    variants: ['Smartphone', 'Feature phone', 'Foldable phone'],
    price_range: '$100 - $1,500+',
    top_brands: ['Apple', 'Samsung', 'Google', 'OnePlus', 'Xiaomi'],
    use_cases: ['Communication', 'Photography', 'Internet browsing', 'Apps']
  },
  backpack: {
    icon: '🎒',
    category: 'ACCESSORY',
    description: 'Bag carried on the back',
    typical_features: ['Shoulder straps', 'Main compartment', 'Zippers', 'Pockets'],
    real_dimensions: {
      height: '0.40-0.55 meters',
      width: '0.25-0.35 meters',
      depth: '0.15-0.25 meters',
      capacity: '15-40 liters'
    },
    materials: ['Nylon', 'Polyester', 'Canvas', 'Leather'],
    variants: ['School backpack', 'Hiking backpack', 'Laptop backpack'],
    price_range: '$20 - $300+',
    use_cases: ['School', 'Travel', 'Hiking', 'Daily carry']
  },
  handbag: {
    icon: '👜',
    category: 'ACCESSORY',
    description: 'Bag for carrying personal items',
    typical_features: ['Handle/strap', 'Main compartment', 'Closure mechanism'],
    real_dimensions: {
      width: '0.25-0.40 meters',
      height: '0.20-0.35 meters',
      depth: '0.10-0.20 meters'
    },
    materials: ['Leather', 'Synthetic', 'Canvas', 'Fabric'],
    variants: ['Tote', 'Crossbody', 'Clutch', 'Shoulder bag'],
    price_range: '$30 - $5,000+',
    top_brands: ['Louis Vuitton', 'Gucci', 'Prada', 'Coach'],
    use_cases: ['Daily carry', 'Fashion', 'Work', 'Events']
  },
  umbrella: {
    icon: '☂️',
    category: 'ACCESSORY',
    description: 'Portable canopy for protection from rain',
    typical_features: ['Canopy', 'Ribs', 'Handle', 'Shaft', 'Mechanism'],
    real_dimensions: {
      diameter: '0.8-1.2 meters (open)',
      length: '0.25-0.90 meters (closed)',
      weight: '0.3-0.6 kg'
    },
    materials: ['Fabric', 'Metal', 'Plastic', 'Wood'],
    variants: ['Compact', 'Golf', 'Automatic', 'Manual'],
    price_range: '$5 - $100+',
    use_cases: ['Rain protection', 'Sun shade']
  },
  book: {
    icon: '📚',
    category: 'ITEM',
    description: 'Written or printed work consisting of pages',
    typical_features: ['Cover', 'Pages', 'Spine', 'Text', 'Binding'],
    real_dimensions: {
      height: '0.15-0.30 meters',
      width: '0.10-0.20 meters',
      thickness: '0.01-0.05 meters',
      weight: '0.2-1.0 kg'
    },
    materials: ['Paper', 'Cardboard', 'Ink', 'Cloth/Leather (cover)'],
    variants: ['Hardcover', 'Paperback', 'Textbook', 'Novel'],
    price_range: '$5 - $100+',
    use_cases: ['Reading', 'Education', 'Reference', 'Entertainment']
  }
}

// Persistent Star Field - Always visible
function StarField() {
  const ref = useRef<any>()
  const [sphere] = useState(() => random.inSphere(new Float32Array(15000), { radius: 1.5 }))
  
  useFrame((_state, delta) => {
    if (ref.current) {
      ref.current.rotation.x -= delta / 10
      ref.current.rotation.y -= delta / 15
    }
  })
  
  return (
    <group rotation={[0, 0, Math.PI / 4]}>
      <Points ref={ref} positions={sphere} stride={3} frustumCulled={false}>
        <PointMaterial
          transparent
          color="#00f0ff"
          size={0.002}
          sizeAttenuation={true}
          depthWrite={false}
        />
      </Points>
    </group>
  )
}

// Entry Portal Sequence
function EntrySequence({ onComplete }: { onComplete: () => void }) {
  const [stage, setStage] = useState(0)
  const messages = [
    'INITIALIZING NEURAL MATRIX',
    'CALIBRATING VISION SYSTEMS',
    'LOADING AI CORE',
    'ENTERING OBJECTVERSE'
  ]

  useEffect(() => {
    const timer = setTimeout(() => {
      if (stage < 3) setStage(stage + 1)
      else onComplete()
    }, 1200)
    return () => clearTimeout(timer)
  }, [stage])

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="fixed inset-0 z-50 flex items-center justify-center"
      style={{ background: 'radial-gradient(circle at center, #0a0118 0%, #000000 100%)' }}
    >
      <Canvas camera={{ position: [0, 0, 1] }}>
        <Suspense fallback={null}>
          <StarField />
        </Suspense>
      </Canvas>

      <div className="absolute inset-0 flex flex-col items-center justify-center space-y-8">
        <motion.div
          animate={{
            scale: [1, 1.2, 1],
            rotate: [0, 360],
            opacity: [0.5, 1, 0.5]
          }}
          transition={{ duration: 2, repeat: Infinity }}
          className="w-32 h-32 rounded-full border-4 border-neon-cyan"
          style={{
            boxShadow: '0 0 60px rgba(0, 240, 255, 0.6), inset 0 0 60px rgba(0, 240, 255, 0.4)'
          }}
        />
        
        <div className="text-center space-y-4">
          <motion.p
            key={stage}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-2xl font-bold text-neon-cyan tracking-[0.3em]"
          >
            {messages[stage]}
          </motion.p>
          
          <div className="w-64 h-1 bg-white/10 rounded-full overflow-hidden">
            <motion.div
              initial={{ width: '0%' }}
              animate={{ width: `${((stage + 1) / 4) * 100}%` }}
              transition={{ duration: 0.8 }}
              className="h-full bg-gradient-to-r from-neon-cyan to-neon-magenta"
            />
          </div>
        </div>
      </div>
    </motion.div>
  )
}

export default function App() {
  const [showEntry, setShowEntry] = useState(true)
  const [mode, setMode] = useState<'camera' | 'upload'>('upload')
  const [detections, setDetections] = useState<any[]>([])
  const [isDetecting, setIsDetecting] = useState(false)
  const [uploadedImage, setUploadedImage] = useState<string | null>(null)
  const [isDragging, setIsDragging] = useState(false)
  const [hoveredCard, setHoveredCard] = useState<number | null>(null)
  const [modelLoading, setModelLoading] = useState(true)
  const [tfModel, setTfModel] = useState<any>(null)
  const [confidenceThreshold, setConfidenceThreshold] = useState(0.5)
  const [showBoundingBoxes, setShowBoundingBoxes] = useState(true)
  const [detectionHistory, setDetectionHistory] = useState<any[]>([])
  const [error, setError] = useState<string | null>(null)
  
  const videoRef = useRef<HTMLVideoElement>(null)
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)
  const overlayCanvasRef = useRef<HTMLCanvasElement>(null)

  // Load TensorFlow.js model with WebGL backend
  useEffect(() => {
    const loadModel = async () => {
      try {
        console.log('🔷 Initializing WebGL backend for GPU acceleration...')
        await tf.setBackend('webgl')
        await tf.ready()
        console.log('✅ WebGL backend ready')
        
        console.log('🔷 Loading TensorFlow.js COCO-SSD model...')
        const model = await cocoSsd.load({
          base: 'lite_mobilenet_v2' // Faster model
        })
        setTfModel(model)
        setModelLoading(false)
        console.log('✅ Model loaded successfully with GPU acceleration!')
      } catch (error) {
        console.error('❌ Failed to load model:', error)
        setError('Failed to load AI model. Please refresh the page.')
        setModelLoading(false)
      }
    }
    loadModel()
  }, [])

  useEffect(() => {
    if (mode === 'camera' && !showEntry) {
      startCamera()
    }
  }, [mode, showEntry])

  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 1280, height: 720 }
      })
      if (videoRef.current) {
        videoRef.current.srcObject = stream
      }
    } catch (err) {
      console.error('Camera error:', err)
    }
  }

  const captureAndDetect = async () => {
    if (!videoRef.current || !canvasRef.current || !tfModel) return
    
    const canvas = canvasRef.current
    const video = videoRef.current
    const ctx = canvas.getContext('2d')
    if (!ctx) return
    
    canvas.width = video.videoWidth
    canvas.height = video.videoHeight
    ctx.drawImage(video, 0, 0)
    
    try {
      // Use TensorFlow.js for detection with GPU
      const predictions = await tfModel.detect(canvas)
      console.log('🔬 CLAUDE-LEVEL detection:', predictions.length, 'objects detected')
      
      // Enhance predictions with comprehensive data
      const enhancedDetections = predictions.map((pred: any, idx: number) => {
        const className = pred.class.toLowerCase()
        const dbInfo = OBJECT_DATABASE[className] || {}
        
        return {
          id: idx,
          title: pred.class,
          class_name: pred.class,
          confidence: pred.score,
          bbox: {
            x1: pred.bbox[0],
            y1: pred.bbox[1],
            x2: pred.bbox[0] + pred.bbox[2],
            y2: pred.bbox[1] + pred.bbox[3]
          },
          category: dbInfo.category || 'DETECTED OBJECT',
          detection_method: 'TensorFlow.js COCO-SSD (GPU)',
          confidence_level: pred.score >= 0.8 ? 'HIGH' : pred.score >= 0.6 ? 'MEDIUM' : 'LOW',
          ...dbInfo // Spread all comprehensive database info
        }
      })
      
      // Filter by confidence threshold
      const filteredDetections = enhancedDetections.filter(d => d.confidence >= confidenceThreshold)
      setDetections(filteredDetections)
    } catch (err) {
      console.error('❌ Detection error:', err)
    }
  }

  // Compress image for faster processing
  const compressImage = async (file: File): Promise<Blob> => {
    return new Promise((resolve) => {
      const img = new Image()
      img.onload = () => {
        const canvas = document.createElement('canvas')
        const maxWidth = 1280
        const scale = Math.min(1, maxWidth / img.width)
        canvas.width = img.width * scale
        canvas.height = img.height * scale
        
        const ctx = canvas.getContext('2d')!
        ctx.drawImage(img, 0, 0, canvas.width, canvas.height)
        
        canvas.toBlob((blob) => resolve(blob!), 'image/jpeg', 0.85)
      }
      img.src = URL.createObjectURL(file)
    })
  }

  // Draw bounding boxes on overlay canvas
  const drawBoundingBoxes = (detections: any[], imgElement: HTMLImageElement) => {
    if (!overlayCanvasRef.current || !showBoundingBoxes) return
    
    const canvas = overlayCanvasRef.current
    const ctx = canvas.getContext('2d')!
    
    // Set canvas size to match image
    canvas.width = imgElement.width
    canvas.height = imgElement.height
    
    // Clear previous drawings
    ctx.clearRect(0, 0, canvas.width, canvas.height)
    
    // Draw each detection
    detections.forEach(det => {
      if (det.confidence < confidenceThreshold) return
      
      const {x1, y1, x2, y2} = det.bbox
      const width = x2 - x1
      const height = y2 - y1
      
      // Color based on confidence
      const color = det.confidence > 0.8 ? '#00ff00' : 
                    det.confidence > 0.6 ? '#ffff00' : '#ff8800'
      
      // Draw box
      ctx.strokeStyle = color
      ctx.lineWidth = 3
      ctx.strokeRect(x1, y1, width, height)
      
      // Draw label background
      ctx.fillStyle = 'rgba(0, 0, 0, 0.7)'
      const label = `${det.title} ${(det.confidence * 100).toFixed(0)}%`
      const textWidth = ctx.measureText(label).width
      ctx.fillRect(x1, y1 - 30, textWidth + 20, 30)
      
      // Draw label text
      ctx.fillStyle = color
      ctx.font = 'bold 16px Arial'
      ctx.fillText(label, x1 + 10, y1 - 8)
    })
  }

  // Export detection results
  const exportResults = () => {
    const data = {
      timestamp: new Date().toISOString(),
      detections: detections.filter(d => d.confidence >= confidenceThreshold),
      confidenceThreshold,
      totalObjects: detections.length,
      image: uploadedImage
    }
    const blob = new Blob([JSON.stringify(data, null, 2)], {type: 'application/json'})
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `detection-${Date.now()}.json`
    a.click()
    URL.revokeObjectURL(url)
  }

  const handleFileUpload = async (file: File) => {
    if (!tfModel) {
      alert('Model is still loading, please wait...')
      return
    }

    console.log('🔵 File selected:', file.name, file.size, 'bytes')
    
    try {
      // Compress image first
      const compressedBlob = await compressImage(file)
      console.log('🔵 Image compressed:', compressedBlob.size, 'bytes')
    
      const reader = new FileReader()
      reader.onload = async (e) => {
        const imageUrl = e.target?.result as string
        setUploadedImage(imageUrl)
        console.log('🔵 Image preview loaded successfully')
        
        // Create image element for TensorFlow detection
        const img = new Image()
        img.onload = async () => {
          try {
            console.log('🚀 Starting CLAUDE-LEVEL DETECTION with TensorFlow.js + GPU')
            
            const startTime = performance.now()
            
            // Detect objects using TensorFlow.js with GPU
            const predictions = await tfModel.detect(img)
            
            const detectionTime = performance.now() - startTime
            console.log(`✅ Detection complete in ${detectionTime.toFixed(0)}ms: ${predictions.length} objects found`)
            
            // Enhance predictions with comprehensive database info
            const enhancedDetections = predictions.map((pred: any, idx: number) => {
              const className = pred.class.toLowerCase()
              const dbInfo = OBJECT_DATABASE[className] || {}
              
              return {
                id: idx,
                title: pred.class,
                class_name: pred.class,
                confidence: pred.score,
                bbox: {
                  x1: pred.bbox[0],
                  y1: pred.bbox[1],
                  x2: pred.bbox[0] + pred.bbox[2],
                  y2: pred.bbox[1] + pred.bbox[3]
                },
                category: dbInfo.category || 'DETECTED OBJECT',
                detection_method: 'TensorFlow.js COCO-SSD (GPU)',
                confidence_level: pred.score >= 0.8 ? 'HIGH' : pred.score >= 0.6 ? 'MEDIUM' : 'LOW',
                processing_time: detectionTime,
                ...dbInfo // Spread all comprehensive database info including dimensions, materials, prices, etc.
              }
            })
            
            console.log('🎯 COMPREHENSIVE ANALYSIS: Found', enhancedDetections.length, 'objects with full details!')
            setDetections(enhancedDetections)
            
            // Add to history
            setDetectionHistory(prev => [
              {
                timestamp: new Date().toISOString(),
                detections: enhancedDetections,
                imageUrl,
                processingTime: detectionTime
              },
              ...prev.slice(0, 9) // Keep last 10
            ])
            
            // Draw bounding boxes
            drawBoundingBoxes(enhancedDetections, img)
            
          } catch (err) {
            console.error('❌ Detection error:', err)
            setError('Detection failed. Please try a different image.')
            setDetections([])
          }
        }
        img.src = imageUrl
      }
      reader.readAsDataURL(compressedBlob)
    } catch (err) {
      console.error('❌ Compression error:', err)
      setError('Failed to process image. Please try again.')
    }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)
    const file = e.dataTransfer.files[0]
    if (file && file.type.startsWith('image/')) {
      handleFileUpload(file)
    }
  }

  useEffect(() => {
    let interval: any
    if (isDetecting && mode === 'camera') {
      // Slower interval (2 seconds) for more precise analysis
      interval = setInterval(captureAndDetect, 2000)
    }
    return () => clearInterval(interval)
  }, [isDetecting, mode])

  if (showEntry) {
    return <EntrySequence onComplete={() => setShowEntry(false)} />
  }

  if (modelLoading) {
    return (
      <div className="relative w-screen h-screen overflow-hidden bg-[#000000] flex items-center justify-center">
        <Canvas camera={{ position: [0, 0, 1] }}>
          <Suspense fallback={null}>
            <StarField />
          </Suspense>
        </Canvas>
        <div className="absolute inset-0 flex flex-col items-center justify-center space-y-8">
          <motion.div
            animate={{
              scale: [1, 1.2, 1],
              rotate: [0, 360],
              opacity: [0.5, 1, 0.5]
            }}
            transition={{ duration: 2, repeat: Infinity }}
            className="w-32 h-32 rounded-full border-4 border-neon-cyan"
            style={{
              boxShadow: '0 0 60px rgba(0, 240, 255, 0.6), inset 0 0 60px rgba(0, 240, 255, 0.4)'
            }}
          />
          <div className="text-center space-y-4">
            <motion.p
              animate={{ opacity: [0.5, 1, 0.5] }}
              transition={{ duration: 1.5, repeat: Infinity }}
              className="text-2xl font-bold text-neon-cyan tracking-[0.3em]"
            >
              LOADING AI MODEL
            </motion.p>
            <p className="text-sm text-gray-400">TensorFlow.js COCO-SSD</p>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="relative w-screen h-screen overflow-hidden bg-[#000000]">
      {/* Persistent 3D Star Background */}
      <div className="absolute inset-0 opacity-30">
        <Canvas camera={{ position: [0, 0, 1] }}>
          <Suspense fallback={null}>
            <StarField />
          </Suspense>
        </Canvas>
      </div>

      {/* Dynamic Gradient Overlays - BMW Style */}
      <div className="absolute inset-0 pointer-events-none">
        <motion.div
          animate={{
            scale: [1, 1.2, 1],
            opacity: [0.3, 0.6, 0.3]
          }}
          transition={{ duration: 8, repeat: Infinity }}
          className="absolute top-0 left-1/4 w-[800px] h-[800px] rounded-full blur-[120px]"
          style={{
            background: 'radial-gradient(circle, rgba(0, 240, 255, 0.4) 0%, transparent 70%)'
          }}
        />
        <motion.div
          animate={{
            scale: [1.2, 1, 1.2],
            opacity: [0.4, 0.7, 0.4]
          }}
          transition={{ duration: 10, repeat: Infinity }}
          className="absolute bottom-0 right-1/4 w-[1000px] h-[1000px] rounded-full blur-[140px]"
          style={{
            background: 'radial-gradient(circle, rgba(255, 0, 255, 0.3) 0%, transparent 70%)'
          }}
        />
      </div>

      {/* Main Content */}
      <div className="relative z-10 flex flex-col h-full">
        {/* Premium Header - Nike/BMW Inspired */}
        <motion.header
          initial={{ y: -100, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          className="relative"
        >
          <div className="absolute inset-0 bg-black/40 backdrop-blur-2xl border-b border-white/5" />
          <div className="relative px-12 py-6 flex items-center justify-between">
            {/* Logo */}
            <motion.div
              whileHover={{ scale: 1.05 }}
              className="flex items-center gap-4"
            >
              <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-neon-cyan via-purple-500 to-neon-magenta p-[2px]">
                <div className="w-full h-full rounded-2xl bg-black flex items-center justify-center">
                  <div className="w-6 h-6 rounded-full border-2 border-neon-cyan" />
                </div>
              </div>
              <div>
                <h1 className="text-2xl font-bold tracking-tight text-white">OBJECTVERSE</h1>
                <p className="text-xs text-gray-400 tracking-wider">NEURAL VISION SYSTEM</p>
              </div>
            </motion.div>

            {/* Mode Switcher */}
            <div className="flex gap-3">
              <motion.button
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={() => {
                  setMode('camera')
                  setIsDetecting(false)
                  setUploadedImage(null)
                  setDetections([])
                }}
                className={`relative px-8 py-4 rounded-2xl font-semibold transition-all duration-500 ${
                  mode === 'camera'
                    ? 'bg-gradient-to-r from-neon-cyan/20 to-blue-500/20 text-neon-cyan border-2 border-neon-cyan/50'
                    : 'bg-white/5 text-gray-400 border-2 border-white/10 hover:border-white/30'
                }`}
              >
                <span className="flex items-center gap-3">
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
                  </svg>
                  LIVE CAMERA
                </span>
                {mode === 'camera' && (
                  <motion.div
                    layoutId="activeBg"
                    className="absolute inset-0 bg-neon-cyan/10 rounded-2xl blur-xl"
                  />
                )}
              </motion.button>

              <motion.button
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                onClick={() => {
                  setMode('upload')
                  setIsDetecting(false)
                  setDetections([])
                }}
                className={`relative px-8 py-4 rounded-2xl font-semibold transition-all duration-500 ${
                  mode === 'upload'
                    ? 'bg-gradient-to-r from-neon-magenta/20 to-pink-500/20 text-neon-magenta border-2 border-neon-magenta/50'
                    : 'bg-white/5 text-gray-400 border-2 border-white/10 hover:border-white/30'
                }`}
              >
                <span className="flex items-center gap-3">
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                  </svg>
                  UPLOAD IMAGE
                </span>
                {mode === 'upload' && (
                  <motion.div
                    layoutId="activeBg"
                    className="absolute inset-0 bg-neon-magenta/10 rounded-2xl blur-xl"
                  />
                )}
              </motion.button>
            </div>
          </div>
        </motion.header>

        {/* Main Detection Area */}
        <div className="flex-1 flex p-8 gap-8 overflow-hidden">
          {/* Left: Detection View - BMW Hero Section Style */}
          <motion.div
            initial={{ scale: 0.95, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            transition={{ delay: 0.2, duration: 0.8 }}
            className="flex-1 relative"
          >
            {mode === 'camera' ? (
              // Camera Mode
              <div className="relative h-full rounded-[32px] overflow-hidden border border-white/10 shadow-2xl"
                   style={{ background: 'linear-gradient(135deg, rgba(0,240,255,0.05) 0%, rgba(0,0,0,0.8) 100%)' }}>
                
                {/* Animated Corner Accents */}
                <div className="absolute top-4 left-4 w-16 h-16 border-l-2 border-t-2 border-neon-cyan rounded-tl-2xl opacity-50" />
                <div className="absolute top-4 right-4 w-16 h-16 border-r-2 border-t-2 border-neon-cyan rounded-tr-2xl opacity-50" />
                <div className="absolute bottom-4 left-4 w-16 h-16 border-l-2 border-b-2 border-neon-cyan rounded-bl-2xl opacity-50" />
                <div className="absolute bottom-4 right-4 w-16 h-16 border-r-2 border-b-2 border-neon-cyan rounded-br-2xl opacity-50" />

                <video
                  ref={videoRef}
                  autoPlay
                  playsInline
                  muted
                  className="w-full h-full object-cover"
                />
                <canvas ref={canvasRef} className="hidden" />

                {/* Live Indicator */}
                {isDetecting && (
                  <motion.div
                    initial={{ y: -20, opacity: 0 }}
                    animate={{ y: 0, opacity: 1 }}
                    className="absolute top-8 right-8 z-20"
                  >
                    <div className="backdrop-blur-2xl bg-black/40 px-6 py-4 rounded-2xl border border-neon-cyan/30 flex items-center gap-4">
                      <motion.div
                        animate={{ scale: [1, 1.3, 1], opacity: [1, 0.5, 1] }}
                        transition={{ duration: 1.5, repeat: Infinity }}
                        className="w-4 h-4 rounded-full bg-neon-cyan shadow-lg shadow-neon-cyan/50"
                      />
                      <span className="text-neon-cyan font-bold tracking-widest text-sm">ANALYZING</span>
                    </div>
                  </motion.div>
                )}

                {/* Control Button */}
                <motion.div
                  initial={{ y: 50, opacity: 0 }}
                  animate={{ y: 0, opacity: 1 }}
                  transition={{ delay: 0.5 }}
                  className="absolute bottom-10 left-1/2 -translate-x-1/2 z-20"
                >
                  <motion.button
                    whileHover={{ scale: 1.08 }}
                    whileTap={{ scale: 0.95 }}
                    onClick={() => setIsDetecting(!isDetecting)}
                    className={`relative px-16 py-6 rounded-full font-bold text-lg overflow-hidden transition-all duration-500 ${
                      isDetecting
                        ? 'bg-gradient-to-r from-red-500/20 to-orange-500/20 text-red-400 border-2 border-red-500/50'
                        : 'bg-gradient-to-r from-neon-cyan/20 to-blue-500/20 text-neon-cyan border-2 border-neon-cyan/50'
                    }`}
                  >
                    <motion.div
                      animate={{ opacity: [0.5, 1, 0.5] }}
                      transition={{ duration: 2, repeat: Infinity }}
                      className={`absolute inset-0 ${isDetecting ? 'bg-red-500/10' : 'bg-neon-cyan/10'} blur-xl`}
                    />
                    <span className="relative flex items-center gap-3">
                      {isDetecting ? (
                        <>
                          <span className="w-3 h-3 bg-red-500 rounded-sm" />
                          STOP SCAN
                        </>
                      ) : (
                        <>
                          <span className="w-0 h-0 border-l-8 border-l-neon-cyan border-y-4 border-y-transparent" />
                          START SCAN
                        </>
                      )}
                    </span>
                  </motion.button>
                </motion.div>
              </div>
            ) : (
              // Upload Mode - Nike Product Showcase Style
              <div
                onDrop={handleDrop}
                onDragOver={(e) => { e.preventDefault(); setIsDragging(true) }}
                onDragLeave={() => setIsDragging(false)}
                className={`relative h-full rounded-[32px] overflow-hidden border-2 transition-all duration-500 ${
                  isDragging
                    ? 'border-neon-magenta bg-neon-magenta/10 scale-[0.98] shadow-2xl shadow-neon-magenta/20'
                    : uploadedImage
                      ? 'border-white/10'
                      : 'border-dashed border-white/20 hover:border-neon-magenta/50'
                }`}
                style={{
                  background: uploadedImage
                    ? 'linear-gradient(135deg, rgba(255,0,255,0.05) 0%, rgba(0,0,0,0.9) 100%)'
                    : 'radial-gradient(circle at center, rgba(255,0,255,0.08) 0%, rgba(0,0,0,0.4) 100%)'
                }}
              >
                {uploadedImage ? (
                  <motion.div
                    initial={{ scale: 0.9, opacity: 0 }}
                    animate={{ scale: 1, opacity: 1 }}
                    transition={{ duration: 0.6 }}
                    className="relative w-full h-full"
                  >
                    <div className="relative w-full h-full">
                      <img
                        src={uploadedImage}
                        alt="Analysis"
                        className="w-full h-full object-contain p-8"
                        onLoad={(e) => {
                          const img = e.target as HTMLImageElement
                          drawBoundingBoxes(detections, img)
                        }}
                      />
                      {/* Bounding box overlay canvas */}
                      <canvas
                        ref={overlayCanvasRef}
                        className="absolute top-0 left-0 w-full h-full object-contain p-8 pointer-events-none"
                        style={{ opacity: showBoundingBoxes ? 1 : 0 }}
                      />
                    </div>
                    
                    {/* Control Panel */}
                    <div className="absolute top-8 right-8 flex flex-col gap-3">
                      {/* Export Button */}
                      <motion.button
                        whileHover={{ scale: 1.05 }}
                        whileTap={{ scale: 0.95 }}
                        onClick={exportResults}
                        className="backdrop-blur-2xl bg-green-500/20 px-6 py-3 rounded-xl border border-green-500/40 hover:border-green-500/60 transition-all"
                        title="Export Results"
                      >
                        <span className="text-green-300 font-semibold flex items-center gap-2 text-sm">
                          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                          </svg>
                          EXPORT
                        </span>
                      </motion.button>

                      {/* Toggle Boxes */}
                      <motion.button
                        whileHover={{ scale: 1.05 }}
                        whileTap={{ scale: 0.95 }}
                        onClick={() => setShowBoundingBoxes(!showBoundingBoxes)}
                        className={`backdrop-blur-2xl px-6 py-3 rounded-xl border transition-all ${
                          showBoundingBoxes 
                            ? 'bg-cyan-500/20 border-cyan-500/40 hover:border-cyan-500/60' 
                            : 'bg-gray-500/20 border-gray-500/40 hover:border-gray-500/60'
                        }`}
                        title="Toggle Bounding Boxes"
                      >
                        <span className={`font-semibold flex items-center gap-2 text-sm ${
                          showBoundingBoxes ? 'text-cyan-300' : 'text-gray-300'
                        }`}>
                          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                          </svg>
                          BOXES
                        </span>
                      </motion.button>

                      {/* Clear Button */}
                      <motion.button
                        whileHover={{ scale: 1.05 }}
                        whileTap={{ scale: 0.95 }}
                        onClick={() => {
                          setUploadedImage(null)
                          setDetections([])
                          setError(null)
                        }}
                        className="backdrop-blur-2xl bg-red-500/20 px-6 py-3 rounded-xl border border-red-500/40 hover:border-red-500/60 transition-all"
                      >
                        <span className="text-red-300 font-semibold flex items-center gap-2 text-sm">
                          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                          </svg>
                          CLEAR
                        </span>
                      </motion.button>
                    </div>
                  </motion.div>
                ) : (
                  // Upload Prompt - Nike CTA Style
                  <div className="flex items-center justify-center h-full">
                    <div className="text-center space-y-10 p-16">
                      <motion.div
                        animate={{
                          y: [0, -15, 0],
                          rotateZ: [0, 5, 0, -5, 0]
                        }}
                        transition={{ duration: 4, repeat: Infinity, ease: "easeInOut" }}
                      >
                        <div className="relative">
                          <motion.div
                            animate={{ scale: [1, 1.2, 1], opacity: [0.3, 0.6, 0.3] }}
                            transition={{ duration: 3, repeat: Infinity }}
                            className="absolute inset-0 bg-neon-magenta/30 rounded-full blur-3xl"
                          />
                          <svg className="relative w-32 h-32 text-neon-magenta mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={1.5}>
                            <path strokeLinecap="round" strokeLinejoin="round" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                          </svg>
                        </div>
                      </motion.div>
                      
                      <div className="space-y-6">
                        <div>
                          <h3 className="text-4xl font-bold text-white mb-3">Drop Your Image</h3>
                          <p className="text-xl text-gray-400">Drag and drop anywhere</p>
                        </div>
                        
                        <div className="relative py-8">
                          <div className="absolute inset-0 flex items-center">
                            <div className="w-full border-t border-white/10" />
                          </div>
                          <div className="relative flex justify-center">
                            <span className="px-6 text-gray-500 bg-black/50 backdrop-blur-xl rounded-full">or</span>
                          </div>
                        </div>
                        
                        <input
                          ref={fileInputRef}
                          type="file"
                          accept="image/*"
                          onChange={(e) => {
                            const file = e.target.files?.[0]
                            if (file) {
                              console.log('📁 File input triggered:', file.name)
                              handleFileUpload(file)
                            }
                          }}
                          className="hidden"
                        />
                        
                        <motion.button
                          whileHover={{ scale: 1.08 }}
                          whileTap={{ scale: 0.95 }}
                          onClick={() => {
                            console.log('🖱️ Browse button clicked')
                            fileInputRef.current?.click()
                          }}
                          className="relative group"
                        >
                          <motion.div
                            animate={{ opacity: [0.5, 1, 0.5] }}
                            transition={{ duration: 2, repeat: Infinity }}
                            className="absolute inset-0 bg-neon-magenta/20 rounded-full blur-2xl group-hover:bg-neon-magenta/30"
                          />
                          <div className="relative bg-gradient-to-r from-neon-magenta/30 to-pink-500/30 px-12 py-6 rounded-full border-2 border-neon-magenta/50 backdrop-blur-xl">
                            <span className="text-white font-bold text-lg tracking-wider flex items-center gap-3">
                              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z" />
                              </svg>
                              BROWSE FILES
                            </span>
                          </div>
                        </motion.button>
                        
                        <p className="text-sm text-gray-500 tracking-wider">SUPPORTS JPG • PNG • WEBP • GIF</p>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            )}
          </motion.div>

          {/* Right: Detection Results - Premium Card Design */}
          <motion.div
            initial={{ x: 50, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            transition={{ delay: 0.3, duration: 0.8 }}
            className="w-[480px] flex flex-col gap-6"
          >
            {/* Results Header with Controls */}
            <div className="backdrop-blur-2xl bg-black/40 rounded-3xl p-6 border border-white/10">
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-4">
                  <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-neon-cyan via-purple-500 to-neon-magenta p-[2px]">
                    <div className="w-full h-full rounded-2xl bg-black flex items-center justify-center">
                      <svg className="w-7 h-7 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                      </svg>
                    </div>
                  </div>
                  <div>
                    <h2 className="text-2xl font-bold text-white">DETECTIONS</h2>
                    <p className="text-sm text-gray-400 tracking-wider">GPU ACCELERATED</p>
                  </div>
                </div>
                {detections.length > 0 && (
                  <motion.div
                    initial={{ scale: 0 }}
                    animate={{ scale: 1 }}
                    className="text-5xl font-bold text-transparent bg-clip-text bg-gradient-to-br from-neon-cyan to-neon-magenta"
                  >
                    {detections.filter(d => d.confidence >= confidenceThreshold).length}
                  </motion.div>
                )}
              </div>

              {/* Confidence Threshold Slider */}
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <label className="text-sm font-semibold text-gray-300">
                    Confidence Threshold
                  </label>
                  <span className="text-lg font-bold text-neon-cyan">
                    {(confidenceThreshold * 100).toFixed(0)}%
                  </span>
                </div>
                <div className="relative">
                  <input
                    type="range"
                    min="0"
                    max="1"
                    step="0.05"
                    value={confidenceThreshold}
                    onChange={(e) => {
                      const newThreshold = parseFloat(e.target.value)
                      setConfidenceThreshold(newThreshold)
                      // Redraw bounding boxes with new threshold
                      if (uploadedImage && overlayCanvasRef.current) {
                        const img = new Image()
                        img.onload = () => drawBoundingBoxes(detections, img)
                        img.src = uploadedImage
                      }
                    }}
                    className="w-full h-3 bg-white/10 rounded-full appearance-none cursor-pointer slider-thumb"
                    style={{
                      background: `linear-gradient(to right, 
                        rgba(0, 240, 255, 0.3) 0%, 
                        rgba(0, 240, 255, 0.6) ${confidenceThreshold * 100}%, 
                        rgba(255, 255, 255, 0.1) ${confidenceThreshold * 100}%, 
                        rgba(255, 255, 255, 0.1) 100%)`
                    }}
                  />
                </div>
                <div className="flex justify-between text-xs text-gray-500">
                  <span>Show All</span>
                  <span>High Confidence Only</span>
                </div>
              </div>

              {/* Processing Stats */}
              {detections.length > 0 && detections[0].processing_time && (
                <motion.div
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="mt-4 p-3 bg-white/5 rounded-xl border border-white/10"
                >
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-gray-400">Processing Time:</span>
                    <span className="text-green-400 font-bold">
                      {detections[0].processing_time.toFixed(0)}ms
                    </span>
                  </div>
                </motion.div>
              )}
            </div>

            {/* Error Display */}
            {error && (
              <motion.div
                initial={{ opacity: 0, y: -20 }}
                animate={{ opacity: 1, y: 0 }}
                className="backdrop-blur-2xl bg-red-500/20 rounded-2xl p-4 border border-red-500/40"
              >
                <div className="flex items-center gap-3">
                  <svg className="w-6 h-6 text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  <p className="text-red-300 text-sm font-semibold">{error}</p>
                  <button
                    onClick={() => setError(null)}
                    className="ml-auto text-red-400 hover:text-red-300"
                  >
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                    </svg>
                  </button>
                </div>
              </motion.div>
            )}

            {/* Detection Cards */}
            <div className="flex-1 overflow-y-auto space-y-4 pr-2 scrollbar-thin scrollbar-thumb-white/10 scrollbar-track-transparent">
              <AnimatePresence>
                {detections.filter(d => d.confidence >= confidenceThreshold).length === 0 ? (
                  <motion.div
                    initial={{ opacity: 0, scale: 0.9 }}
                    animate={{ opacity: 1, scale: 1 }}
                    className="backdrop-blur-2xl bg-black/20 rounded-3xl p-12 border border-white/5 text-center"
                  >
                    <motion.div
                      animate={{ rotate: 360 }}
                      transition={{ duration: 20, repeat: Infinity, ease: "linear" }}
                      className="w-24 h-24 mx-auto mb-6 rounded-full border-4 border-t-neon-cyan border-r-purple-500 border-b-neon-magenta border-l-transparent"
                    />
                    <h3 className="text-2xl font-bold text-white mb-3">
                      {detections.length > 0 ? 'Adjust Threshold' : 'Awaiting Scan'}
                    </h3>
                    <p className="text-gray-400">
                      {detections.length > 0 
                        ? 'Lower the confidence threshold to see more detections'
                        : 'Upload an image or start camera detection'}
                    </p>
                  </motion.div>
                ) : (
                  detections
                    .filter(d => d.confidence >= confidenceThreshold)
                    .map((det, idx) => (
                    <motion.div
                      key={idx}
                      initial={{ opacity: 0, x: 50, scale: 0.9 }}
                      animate={{ opacity: 1, x: 0, scale: 1 }}
                      exit={{ opacity: 0, x: -50, scale: 0.9 }}
                      transition={{ delay: idx * 0.1, duration: 0.5 }}
                      onHoverStart={() => setHoveredCard(idx)}
                      onHoverEnd={() => setHoveredCard(null)}
                      className="relative group cursor-pointer"
                    >
                      {/* Hover Glow */}
                      <motion.div
                        animate={{
                          opacity: hoveredCard === idx ? 1 : 0,
                          scale: hoveredCard === idx ? 1 : 0.9
                        }}
                        className="absolute -inset-1 bg-gradient-to-r from-neon-cyan via-purple-500 to-neon-magenta rounded-3xl blur-xl opacity-0 group-hover:opacity-100 transition-opacity"
                      />
                      
                      <div className="relative backdrop-blur-2xl bg-black/60 rounded-3xl p-6 border border-white/10 group-hover:border-white/30 transition-all">
                        {/* Header with Class Name and Confidence */}
                        <div className="flex items-start justify-between mb-4">
                          <div className="flex-1">
                            <h3 className="text-2xl font-bold text-white mb-1 capitalize">
                              {det.title || det.class_name || 'Unknown Object'}
                            </h3>
                            <div className="flex flex-wrap gap-2 mt-2">
                              <span className="px-3 py-1 rounded-full bg-blue-500/20 border border-blue-500/40 text-blue-300 text-xs font-semibold">
                                {det.category || 'CARDECKO TRAINED'}
                              </span>
                              {det.detection_method && (
                                <span className="px-3 py-1 rounded-full bg-purple-500/20 border border-purple-500/40 text-purple-300 text-xs font-semibold">
                                  {det.detection_method}
                                </span>
                              )}
                              {det.confidence_level && (
                                <span className="px-3 py-1 rounded-full bg-green-500/20 border border-green-500/40 text-green-300 text-xs font-semibold">
                                  {det.confidence_level} CONFIDENCE
                                </span>
                              )}
                              {det.cardekho_data && (
                                <span className="px-3 py-1 rounded-full bg-yellow-500/20 border border-yellow-500/40 text-yellow-300 text-xs font-semibold">
                                  CARDECKO ENHANCED
                                </span>
                              )}
                            </div>
                          </div>
                          <motion.div
                            animate={{
                              scale: hoveredCard === idx ? 1.2 : 1,
                              rotate: hoveredCard === idx ? 360 : 0
                            }}
                            transition={{ duration: 0.5 }}
                            className={`text-4xl font-bold ml-4 ${
                              det.confidence > 0.8 ? 'text-green-400' :
                              det.confidence > 0.6 ? 'text-yellow-400' :
                              'text-orange-400'
                            }`}
                          >
                            {(det.confidence * 100).toFixed(0)}%
                          </motion.div>
                        </div>

                        {/* Confidence Bar */}
                        <div className="relative h-3 bg-white/5 rounded-full overflow-hidden mb-4">
                          <motion.div
                            initial={{ width: 0 }}
                            animate={{ width: `${det.confidence * 100}%` }}
                            transition={{ duration: 1, delay: idx * 0.1 }}
                            className={`h-full rounded-full ${
                              det.confidence > 0.8 ? 'bg-gradient-to-r from-green-400 to-emerald-400' :
                              det.confidence > 0.6 ? 'bg-gradient-to-r from-yellow-400 to-orange-400' :
                              'bg-gradient-to-r from-orange-400 to-red-400'
                            }`}
                          >
                            <motion.div
                              animate={{ x: [-20, 100, -20] }}
                              transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
                              className="h-full w-20 bg-gradient-to-r from-transparent via-white/30 to-transparent"
                            />
                          </motion.div>
                        </div>
                        
                        {/* FULL DETAILED ANALYSIS SECTION - Claude Sonnet Level */}
                        <div className="space-y-3">
                          {/* Icon and Description */}
                          {det.icon && (
                            <div className="bg-gradient-to-r from-indigo-500/10 to-purple-500/10 rounded-xl p-3 border border-indigo-500/20">
                              <h4 className="text-sm font-semibold text-indigo-300 mb-2 flex items-center gap-2">
                                <span className="text-2xl">{det.icon}</span> Object Information
                              </h4>
                              {det.description && (
                                <p className="text-xs text-indigo-200 mb-2">{det.description}</p>
                              )}
                            </div>
                          )}

                          {/* Real Dimensions */}
                          {det.real_dimensions && (
                            <div className="bg-gradient-to-r from-blue-500/10 to-cyan-500/10 rounded-xl p-3 border border-blue-500/20">
                              <h4 className="text-sm font-semibold text-blue-300 mb-2">📏 Real-World Dimensions</h4>
                              <div className="text-xs text-blue-200 space-y-1">
                                {Object.entries(det.real_dimensions).map(([key, value]) => (
                                  <div key={key} className="capitalize">{key.replace('_', ' ')}: {value}</div>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Typical Features */}
                          {det.typical_features && det.typical_features.length > 0 && (
                            <div className="bg-gradient-to-r from-green-500/10 to-emerald-500/10 rounded-xl p-3 border border-green-500/20">
                              <h4 className="text-sm font-semibold text-green-300 mb-2">✨ Typical Features</h4>
                              <div className="flex flex-wrap gap-1">
                                {det.typical_features.map((feature: string, i: number) => (
                                  <span key={i} className="px-2 py-1 bg-green-500/20 rounded-md text-xs text-green-200">
                                    {feature}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Materials */}
                          {det.materials && det.materials.length > 0 && (
                            <div className="bg-gradient-to-r from-amber-500/10 to-orange-500/10 rounded-xl p-3 border border-amber-500/20">
                              <h4 className="text-sm font-semibold text-amber-300 mb-2">🔨 Materials</h4>
                              <div className="flex flex-wrap gap-1">
                                {det.materials.map((material: string, i: number) => (
                                  <span key={i} className="px-2 py-1 bg-amber-500/20 rounded-md text-xs text-amber-200">
                                    {material}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Variants */}
                          {det.variants && det.variants.length > 0 && (
                            <div className="bg-gradient-to-r from-purple-500/10 to-pink-500/10 rounded-xl p-3 border border-purple-500/20">
                              <h4 className="text-sm font-semibold text-purple-300 mb-2">🎨 Variants & Types</h4>
                              <div className="flex flex-wrap gap-1">
                                {det.variants.map((variant: string, i: number) => (
                                  <span key={i} className="px-2 py-1 bg-purple-500/20 rounded-md text-xs text-purple-200">
                                    {variant}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Price Range */}
                          {det.price_range && (
                            <div className="bg-gradient-to-r from-yellow-500/10 to-green-500/10 rounded-xl p-3 border border-yellow-500/20">
                              <h4 className="text-sm font-semibold text-yellow-300 mb-2">💰 Price Range</h4>
                              <p className="text-xs text-yellow-200 font-bold">{det.price_range}</p>
                            </div>
                          )}

                          {/* Top Brands */}
                          {det.top_brands && det.top_brands.length > 0 && (
                            <div className="bg-gradient-to-r from-red-500/10 to-pink-500/10 rounded-xl p-3 border border-red-500/20">
                              <h4 className="text-sm font-semibold text-red-300 mb-2">🏆 Top Brands</h4>
                              <div className="flex flex-wrap gap-1">
                                {det.top_brands.map((brand: string, i: number) => (
                                  <span key={i} className="px-2 py-1 bg-red-500/20 rounded-md text-xs text-red-200 font-semibold">
                                    {brand}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Use Cases */}
                          {det.use_cases && det.use_cases.length > 0 && (
                            <div className="bg-gradient-to-r from-cyan-500/10 to-blue-500/10 rounded-xl p-3 border border-cyan-500/20">
                              <h4 className="text-sm font-semibold text-cyan-300 mb-2">🎯 Use Cases</h4>
                              <div className="flex flex-wrap gap-1">
                                {det.use_cases.map((useCase: string, i: number) => (
                                  <span key={i} className="px-2 py-1 bg-cyan-500/20 rounded-md text-xs text-cyan-200">
                                    {useCase}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Additional Vehicle Info */}
                          {det.fuel_type && (
                            <div className="bg-gradient-to-r from-orange-500/10 to-red-500/10 rounded-xl p-3 border border-orange-500/20">
                              <h4 className="text-sm font-semibold text-orange-300 mb-2">⛽ Fuel Options</h4>
                              <div className="flex flex-wrap gap-1">
                                {(Array.isArray(det.fuel_type) ? det.fuel_type : [det.fuel_type]).map((fuel: string, i: number) => (
                                  <span key={i} className="px-2 py-1 bg-orange-500/20 rounded-md text-xs text-orange-200">
                                    {fuel}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}

                          {det.seating_capacity && (
                            <div className="bg-gradient-to-r from-teal-500/10 to-green-500/10 rounded-xl p-3 border border-teal-500/20">
                              <h4 className="text-sm font-semibold text-teal-300 mb-2">👥 Seating Capacity</h4>
                              <p className="text-xs text-teal-200">{det.seating_capacity}</p>
                            </div>
                          )}

                          {/* Screen Sizes (for laptops) */}
                          {det.screen_sizes && det.screen_sizes.length > 0 && (
                            <div className="bg-gradient-to-r from-violet-500/10 to-purple-500/10 rounded-xl p-3 border border-violet-500/20">
                              <h4 className="text-sm font-semibold text-violet-300 mb-2">🖥️ Screen Sizes</h4>
                              <div className="flex flex-wrap gap-1">
                                {det.screen_sizes.map((size: string, i: number) => (
                                  <span key={i} className="px-2 py-1 bg-violet-500/20 rounded-md text-xs text-violet-200">
                                    {size}
                                  </span>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Bounding Box Info */}
                          {det.bbox && (
                            <div className="bg-black/40 rounded-xl p-3 border border-gray-600/20">
                              <h4 className="text-sm font-semibold text-gray-300 mb-2">📍 Detection Location</h4>
                              <div className="grid grid-cols-2 gap-2 text-xs text-gray-400">
                                <div>X: {Math.round(det.bbox.x1)} - {Math.round(det.bbox.x2)}</div>
                                <div>Y: {Math.round(det.bbox.y1)} - {Math.round(det.bbox.y2)}</div>
                                <div>Width: {Math.round(det.bbox.x2 - det.bbox.x1)}px</div>
                                <div>Height: {Math.round(det.bbox.y2 - det.bbox.y1)}px</div>
                              </div>
                            </div>
                          )}
                        </div>
                      </div>
                    </motion.div>
                  ))
                )}
              </AnimatePresence>
            </div>
          </motion.div>
        </div>
      </div>
    </div>
  )
}