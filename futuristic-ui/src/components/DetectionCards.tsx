import { motion, AnimatePresence } from 'framer-motion'
import { Sparkles, Tag, Palette, Box } from 'lucide-react'

interface Detection {
  id: string
  class_name: string
  confidence: number
  color?: string
  brand?: string
  material?: string
  shape?: string
  additional_info?: {
    enhanced_name?: string
    classification_confidence?: number
    reasoning?: string
    claude_analysis?: string
    analysis_reliability?: string
    visual_features?: {
      colors?: any
      shape?: any
      texture?: any
      size?: any
      context?: any
    }
    characteristics?: string[]
    possible_brands?: string[]
    details?: string[]
    color_analysis?: any
    shape_analysis?: any
  }
}

interface DetectionCardsProps {
  detections: Detection[]
}

const DetectionCards = ({ detections }: DetectionCardsProps) => {
  if (detections.length === 0) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <motion.div
          className="text-center text-gray-500"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.5 }}
        >
          <Sparkles className="w-12 h-12 mx-auto mb-4 opacity-30" />
          <p>No objects detected yet</p>
          <p className="text-sm mt-2">Scan to reveal insights</p>
        </motion.div>
      </div>
    )
  }

  return (
    <div className="flex-1 overflow-y-auto space-y-4 pr-2 custom-scrollbar">
      <AnimatePresence>
        {detections.map((detection, index) => (
          <motion.div
            key={detection.id}
            className="glass holo-card rounded-2xl p-4 border border-neon-cyan/30 hover:border-neon-cyan/60 transition-all cursor-pointer"
            initial={{ opacity: 0, x: 50, scale: 0.9 }}
            animate={{ opacity: 1, x: 0, scale: 1 }}
            exit={{ opacity: 0, x: -50, scale: 0.9 }}
            transition={{ duration: 0.5, delay: index * 0.1 }}
            whileHover={{ scale: 1.02, y: -5 }}
          >
            {/* Header */}
            <div className="flex items-center justify-between mb-3">
              <div>
                <h3 className="text-lg font-bold text-neon-cyan capitalize">
                  {detection.additional_info?.enhanced_name || detection.class_name.replace('_', ' ')}
                </h3>
                {detection.additional_info?.analysis_reliability && (
                  <p className="text-xs text-neon-magenta/70 mt-1">
                    {detection.additional_info.analysis_reliability === 'claude_intelligence' && '🧠 Claude-Level Analysis'}
                    {detection.additional_info.analysis_reliability === 'experimental' && '🔬 Enhanced Detection'}
                    {detection.additional_info.analysis_reliability === 'insufficient_data' && '⚠️ Limited Data'}
                  </p>
                )}
              </div>
              <div className="text-right">
                <motion.div
                  className="px-3 py-1 rounded-full bg-neon-cyan/20 text-neon-cyan text-sm font-mono"
                  animate={{ scale: [1, 1.1, 1] }}
                  transition={{ duration: 2, repeat: Infinity }}
                >
                  {((detection.additional_info?.classification_confidence || detection.confidence) * 100).toFixed(0)}%
                </motion.div>
                {detection.additional_info?.classification_confidence !== detection.confidence && (
                  <p className="text-xs text-gray-400 mt-1">
                    Original: {(detection.confidence * 100).toFixed(0)}%
                  </p>
                )}
              </div>
            </div>

            {/* Claude-Level Reasoning */}
            {detection.additional_info?.reasoning && (
              <motion.div
                className="mb-4 p-3 rounded-lg bg-gradient-to-r from-neon-magenta/10 to-neon-cyan/10 border border-neon-magenta/30"
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 }}
              >
                <div className="flex items-start gap-2">
                  <Sparkles className="w-4 h-4 text-neon-magenta mt-0.5 flex-shrink-0" />
                  <div>
                    <p className="text-xs text-neon-magenta font-semibold mb-1">Visual Intelligence Analysis</p>
                    <p className="text-sm text-gray-300 leading-relaxed">
                      {detection.additional_info.reasoning}
                    </p>
                  </div>
                </div>
              </motion.div>
            )}

            {/* Claude Analysis Details */}
            {detection.additional_info?.claude_analysis && (
              <motion.div
                className="mb-4 p-3 rounded-lg bg-gradient-to-r from-neon-cyan/10 to-blue-500/10 border border-neon-cyan/30"
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.15 }}
              >
                <div className="flex items-start gap-2">
                  <div className="text-neon-cyan text-xs font-bold">🧠</div>
                  <div>
                    <p className="text-xs text-neon-cyan font-semibold mb-1">Claude Sonnet Analysis</p>
                    <p className="text-sm text-gray-300 leading-relaxed">
                      {detection.additional_info.claude_analysis}
                    </p>
                  </div>
                </div>
              </motion.div>
            )}

            {/* Attributes Grid */}
            <div className="space-y-2">
              {detection.color && (
                <motion.div
                  className="flex items-center gap-2 text-sm"
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.2 }}
                >
                  <Palette className="w-4 h-4 text-neon-magenta" />
                  <span className="text-gray-400">Color:</span>
                  <span className="font-semibold text-white capitalize">
                    {detection.color}
                  </span>
                  <div
                    className="w-4 h-4 rounded-full border border-white/30 ml-auto"
                    style={{ backgroundColor: detection.color }}
                  />
                </motion.div>
              )}

              {detection.brand && (
                <motion.div
                  className="flex items-center gap-2 text-sm"
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.3 }}
                >
                  <Tag className="w-4 h-4 text-neon-magenta" />
                  <span className="text-gray-400">Brand:</span>
                  <span className="font-semibold text-white">{detection.brand}</span>
                </motion.div>
              )}

              {detection.material && (
                <motion.div
                  className="flex items-center gap-2 text-sm"
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.4 }}
                >
                  <Box className="w-4 h-4 text-neon-magenta" />
                  <span className="text-gray-400">Material:</span>
                  <span className="font-semibold text-white capitalize">
                    {detection.material}
                  </span>
                </motion.div>
              )}

              {detection.shape && (
                <motion.div
                  className="flex items-center gap-2 text-sm"
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.5 }}
                >
                  <Sparkles className="w-4 h-4 text-neon-magenta" />
                  <span className="text-gray-400">Shape:</span>
                  <span className="font-semibold text-white capitalize">
                    {detection.shape}
                  </span>
                </motion.div>
              )}

              {/* Enhanced Visual Features */}
              {detection.additional_info?.visual_features && (
                <div className="mt-3 pt-3 border-t border-gray-700/50">
                  <p className="text-xs text-neon-cyan font-semibold mb-2">🔍 Visual Analysis</p>
                  
                  {/* Color Analysis */}
                  {detection.additional_info.visual_features.colors && (
                    <motion.div
                      className="flex items-center gap-2 text-xs mb-1"
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: 0.6 }}
                    >
                      <span className="text-gray-500">Colors:</span>
                      <span className="text-gray-300">
                        {detection.additional_info.visual_features.colors.dominant_colors?.slice(0, 3).join(', ') || 'Analyzing...'}
                      </span>
                    </motion.div>
                  )}

                  {/* Shape Analysis */}
                  {detection.additional_info.visual_features.shape && (
                    <motion.div
                      className="flex items-center gap-2 text-xs mb-1"
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: 0.7 }}
                    >
                      <span className="text-gray-500">Geometry:</span>
                      <span className="text-gray-300">
                        {detection.additional_info.visual_features.shape.rectangularity > 0.7 ? 'Rectangular' :
                         detection.additional_info.visual_features.shape.roundness > 0.7 ? 'Circular' : 'Irregular'}
                      </span>
                    </motion.div>
                  )}

                  {/* Texture Analysis */}
                  {detection.additional_info.visual_features.texture && (
                    <motion.div
                      className="flex items-center gap-2 text-xs mb-1"
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: 0.8 }}
                    >
                      <span className="text-gray-500">Texture:</span>
                      <span className="text-gray-300">
                        {detection.additional_info.visual_features.texture.smoothness > 0.7 ? 'Smooth' :
                         detection.additional_info.visual_features.texture.roughness > 0.7 ? 'Rough' : 'Mixed'}
                      </span>
                    </motion.div>
                  )}

                  {/* Size Analysis */}
                  {detection.additional_info.visual_features.size && (
                    <motion.div
                      className="flex items-center gap-2 text-xs"
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: 0.9 }}
                    >
                      <span className="text-gray-500">Size:</span>
                      <span className="text-gray-300 capitalize">
                        {detection.additional_info.visual_features.size.size_category || 'Medium'}
                      </span>
                    </motion.div>
                  )}
                </div>
              )}

              {/* Characteristics */}
              {detection.additional_info?.characteristics && detection.additional_info.characteristics.length > 0 && (
                <motion.div
                  className="mt-3 pt-3 border-t border-gray-700/50"
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 1.0 }}
                >
                  <p className="text-xs text-neon-magenta font-semibold mb-2">✨ Key Features</p>
                  <div className="flex flex-wrap gap-1">
                    {detection.additional_info.characteristics.slice(0, 4).map((char, idx) => (
                      <span
                        key={idx}
                        className="px-2 py-1 text-xs bg-neon-magenta/20 text-neon-magenta rounded-full"
                      >
                        {char}
                      </span>
                    ))}
                  </div>
                </motion.div>
              )}

              {/* Possible Brands */}
              {detection.additional_info?.possible_brands && detection.additional_info.possible_brands.length > 0 && (
                <motion.div
                  className="mt-3 pt-3 border-t border-gray-700/50"
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 1.1 }}
                >
                  <p className="text-xs text-neon-cyan font-semibold mb-2">🏷️ Detected Brands</p>
                  <div className="flex flex-wrap gap-1">
                    {detection.additional_info.possible_brands.slice(0, 3).map((brand, idx) => (
                      <span
                        key={idx}
                        className="px-2 py-1 text-xs bg-neon-cyan/20 text-neon-cyan rounded-full font-semibold"
                      >
                        {brand}
                      </span>
                    ))}
                  </div>
                </motion.div>
              )}
            </div>

            {/* Bottom glow line */}
            <motion.div
              className="h-px w-full mt-3 bg-gradient-to-r from-transparent via-neon-cyan to-transparent"
              animate={{ opacity: [0.3, 1, 0.3] }}
              transition={{ duration: 2, repeat: Infinity }}
            />
          </motion.div>
        ))}
      </AnimatePresence>
    </div>
  )
}

export default DetectionCards
