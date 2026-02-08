import { useRef, useEffect } from 'react'
import { motion } from 'framer-motion'

interface Detection {
  id: string
  bbox: number[]
  class_name: string
  confidence: number
}

interface DetectionFeedProps {
  videoRef: React.RefObject<HTMLVideoElement>
  isActive: boolean
  detections: Detection[]
}

const DetectionFeed = ({ videoRef, isActive, detections }: DetectionFeedProps) => {
  const canvasRef = useRef<HTMLCanvasElement>(null)

  // Draw bounding boxes on canvas
  useEffect(() => {
    if (!canvasRef.current || !videoRef.current || detections.length === 0) return

    const canvas = canvasRef.current
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height)

    // Draw each detection
    detections.forEach((detection) => {
      const [x1, y1, x2, y2] = detection.bbox
      const width = x2 - x1
      const height = y2 - y1

      // Draw glowing box
      ctx.strokeStyle = '#00ffff'
      ctx.lineWidth = 3
      ctx.shadowBlur = 15
      ctx.shadowColor = '#00ffff'
      ctx.strokeRect(x1, y1, width, height)

      // Draw label background
      ctx.fillStyle = 'rgba(0, 255, 255, 0.8)'
      ctx.fillRect(x1, y1 - 30, width, 30)

      // Draw label text
      ctx.fillStyle = '#000000'
      ctx.font = 'bold 14px monospace'
      ctx.fillText(
        `${detection.class_name} ${(detection.confidence * 100).toFixed(0)}%`,
        x1 + 5,
        y1 - 10
      )

      // Reset shadow
      ctx.shadowBlur = 0
    })
  }, [detections, videoRef])

  return (
    <div className="relative flex-1 bg-black/50 rounded-2xl overflow-hidden border border-neon-cyan/30">
      {/* Video feed or placeholder */}
      {isActive ? (
        <>
          <video
            ref={videoRef}
            autoPlay
            playsInline
            className="w-full h-full object-contain"
          />
          <canvas
            ref={canvasRef}
            className="absolute inset-0 w-full h-full"
            width={1280}
            height={720}
          />
        </>
      ) : (
        <div className="absolute inset-0 flex items-center justify-center">
          <motion.div
            className="text-center"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.5 }}
          >
            <motion.div
              className="w-32 h-32 mx-auto mb-6 rounded-full border-4 border-neon-cyan/30 flex items-center justify-center"
              animate={{
                boxShadow: [
                  "0 0 20px rgba(0, 255, 255, 0.3)",
                  "0 0 40px rgba(0, 255, 255, 0.6)",
                  "0 0 20px rgba(0, 255, 255, 0.3)",
                ],
              }}
              transition={{ duration: 2, repeat: Infinity }}
            >
              <div className="w-20 h-20 border-4 border-neon-cyan rounded-full animate-ping" />
            </motion.div>
            <p className="text-gray-400 text-lg">
              Start camera or upload an image to begin detection
            </p>
          </motion.div>
        </div>
      )}

      {/* Crosshair overlay */}
      {isActive && (
        <div className="absolute inset-0 pointer-events-none">
          <div className="absolute top-1/2 left-0 w-full h-px bg-neon-cyan/20" />
          <div className="absolute top-0 left-1/2 w-px h-full bg-neon-cyan/20" />
        </div>
      )}

      {/* Corner markers */}
      {isActive && ['top-left', 'top-right', 'bottom-left', 'bottom-right'].map((corner) => (
        <motion.div
          key={corner}
          className={`absolute w-8 h-8 border-neon-cyan ${
            corner.includes('top') ? 'border-t-2' : 'border-b-2'
          } ${corner.includes('left') ? 'border-l-2' : 'border-r-2'}`}
          style={{
            [corner.split('-')[0]]: '1rem',
            [corner.split('-')[1]]: '1rem',
          }}
          animate={{ opacity: [0.3, 1, 0.3] }}
          transition={{ duration: 2, repeat: Infinity }}
        />
      ))}
    </div>
  )
}

export default DetectionFeed
