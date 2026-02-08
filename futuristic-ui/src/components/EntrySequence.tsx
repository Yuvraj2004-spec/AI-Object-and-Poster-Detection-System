import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'

interface EntrySequenceProps {
  onComplete: () => void
  isReady: boolean
}

const EntrySequence = ({ onComplete, isReady }: EntrySequenceProps) => {
  const [stage, setStage] = useState(0)

  const stages = [
    "Initializing neural matrix...",
    "Calibrating vision systems...",
    "Loading AI core...",
    "Entering Objectverse..."
  ]

  useEffect(() => {
    const intervals = [0, 1200, 2400, 3600]
    const timers = intervals.map((delay, index) =>
      setTimeout(() => setStage(index), delay)
    )

    return () => timers.forEach(clearTimeout)
  }, [])

  useEffect(() => {
    if (isReady && stage === 3) {
      const timer = setTimeout(onComplete, 1000)
      return () => clearTimeout(timer)
    }
  }, [isReady, stage, onComplete])

  return (
    <div className="relative w-full h-screen flex items-center justify-center bg-black overflow-hidden">
      {/* Animated background particles */}
      <div className="absolute inset-0">
        {Array.from({ length: 50 }).map((_, i) => (
          <motion.div
            key={i}
            className="absolute w-1 h-1 bg-neon-cyan rounded-full"
            style={{
              left: `${Math.random() * 100}%`,
              top: `${Math.random() * 100}%`,
            }}
            animate={{
              opacity: [0, 1, 0],
              scale: [0, 1.5, 0],
            }}
            transition={{
              duration: 2 + Math.random() * 2,
              repeat: Infinity,
              delay: Math.random() * 2,
            }}
          />
        ))}
      </div>

      {/* Central energy core */}
      <motion.div
        className="relative z-10 flex flex-col items-center"
        initial={{ scale: 0, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ duration: 1.5, ease: "easeOut" }}
      >
        {/* Glowing core circle */}
        <motion.div
          className="relative w-32 h-32 rounded-full"
          animate={{
            boxShadow: [
              "0 0 20px 10px rgba(0, 255, 255, 0.3)",
              "0 0 60px 20px rgba(0, 255, 255, 0.6), 0 0 100px 30px rgba(255, 0, 255, 0.4)",
              "0 0 20px 10px rgba(0, 255, 255, 0.3)",
            ],
          }}
          transition={{ duration: 2, repeat: Infinity }}
        >
          <div className="absolute inset-0 rounded-full bg-gradient-to-r from-neon-cyan to-neon-magenta opacity-70 blur-xl" />
          <div className="absolute inset-4 rounded-full bg-gradient-to-r from-neon-cyan to-neon-magenta animate-spin" 
               style={{ animationDuration: '3s' }} />
          <div className="absolute inset-8 rounded-full bg-black" />
          
          {/* Inner pulsing dot */}
          <motion.div
            className="absolute inset-0 flex items-center justify-center"
            animate={{ scale: [1, 1.2, 1] }}
            transition={{ duration: 1.5, repeat: Infinity }}
          >
            <div className="w-4 h-4 rounded-full bg-neon-cyan" />
          </motion.div>
        </motion.div>

        {/* Text sequence */}
        <motion.div
          className="mt-12 text-center"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
        >
          <AnimatePresence mode="wait">
            <motion.p
              key={stage}
              className="text-xl font-light text-neon-cyan neon-glow tracking-wider"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ duration: 0.5 }}
            >
              {stages[stage]}
            </motion.p>
          </AnimatePresence>

          {/* Loading progress bar */}
          <div className="mt-6 w-64 h-1 bg-gray-800 rounded-full overflow-hidden">
            <motion.div
              className="h-full bg-gradient-to-r from-neon-cyan to-neon-magenta"
              initial={{ width: "0%" }}
              animate={{ width: isReady ? "100%" : `${(stage + 1) * 25}%` }}
              transition={{ duration: 0.8, ease: "easeInOut" }}
            />
          </div>
        </motion.div>

        {/* Orbiting rings */}
        {[1, 2, 3].map((ring) => (
          <motion.div
            key={ring}
            className="absolute w-full h-full border border-neon-cyan/20 rounded-full"
            style={{
              width: `${100 + ring * 50}px`,
              height: `${100 + ring * 50}px`,
            }}
            animate={{ rotate: 360 }}
            transition={{
              duration: 10 + ring * 2,
              repeat: Infinity,
              ease: "linear",
            }}
          />
        ))}
      </motion.div>

      {/* Grid overlay effect */}
      <div 
        className="absolute inset-0 opacity-10"
        style={{
          backgroundImage: `
            linear-gradient(rgba(0, 255, 255, 0.3) 1px, transparent 1px),
            linear-gradient(90deg, rgba(0, 255, 255, 0.3) 1px, transparent 1px)
          `,
          backgroundSize: '50px 50px'
        }}
      />
    </div>
  )
}

export default EntrySequence
