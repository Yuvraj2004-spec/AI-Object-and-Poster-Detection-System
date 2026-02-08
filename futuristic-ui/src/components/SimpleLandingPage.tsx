import React from 'react';

interface SimpleLandingPageProps {
  onAdvancedMode?: () => void;
}

const SimpleLandingPage: React.FC<SimpleLandingPageProps> = ({ onAdvancedMode }) => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-black to-gray-800 text-white">
      {/* Header */}
      <header className="px-6 py-8">
        <div className="max-w-7xl mx-auto text-center">
          <h1 className="text-6xl font-bold mb-4 bg-gradient-to-r from-cyan-400 to-purple-500 bg-clip-text text-transparent">
            AI DETECTION SYSTEM
          </h1>
          <p className="text-xl text-gray-300 mb-8">
            Universal Object Recognition with Claude-Level Accuracy
          </p>
          <div className="flex justify-center space-x-6 text-sm text-cyan-400">
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse" />
              <span>YOLO ACTIVE</span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-blue-400 rounded-full animate-pulse" />
              <span>AI READY</span>
            </div>
          </div>
        </div>
      </header>

      {/* Upload Section */}
      <section className="px-6 py-12">
        <div className="max-w-4xl mx-auto">
          <div className="border-2 border-dashed border-cyan-500/50 rounded-2xl p-12 text-center bg-black/20">
            <div className="space-y-6">
              <div className="w-16 h-16 mx-auto bg-gradient-to-r from-cyan-500 to-purple-600 rounded-full flex items-center justify-center">
                <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                </svg>
              </div>
              <h2 className="text-3xl font-bold">Upload Any Object</h2>
              <p className="text-gray-400 text-lg">
                Cars, electronics, furniture, food, people, animals - our AI recognizes everything
              </p>
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <button 
                  className="px-8 py-4 bg-gradient-to-r from-cyan-500 to-purple-600 rounded-full font-bold text-lg hover:scale-105 transition-transform"
                  onClick={() => document.getElementById('fileInput')?.click()}
                >
                  Browse Files
                </button>
                {onAdvancedMode && (
                  <button 
                    className="px-8 py-4 bg-gradient-to-r from-purple-500 to-pink-600 rounded-full font-bold text-lg hover:scale-105 transition-transform"
                    onClick={onAdvancedMode}
                  >
                    Advanced Mode
                  </button>
                )}
              </div>
              <input 
                id="fileInput" 
                type="file" 
                accept="image/*" 
                className="hidden"
                onChange={(e) => console.log('File selected:', e.target.files?.[0])}
              />
            </div>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="px-6 py-16">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-4xl font-bold text-center mb-12">System Capabilities</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="bg-black/30 rounded-2xl p-6 border border-cyan-500/20">
              <div className="w-12 h-12 bg-cyan-500 rounded-lg flex items-center justify-center mb-4">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                </svg>
              </div>
              <h3 className="text-xl font-bold mb-2">Universal Detection</h3>
              <p className="text-gray-400">
                Recognizes any object with high accuracy using advanced AI models
              </p>
            </div>

            <div className="bg-black/30 rounded-2xl p-6 border border-purple-500/20">
              <div className="w-12 h-12 bg-purple-500 rounded-lg flex items-center justify-center mb-4">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              </div>
              <h3 className="text-xl font-bold mb-2">Real-Time Analysis</h3>
              <p className="text-gray-400">
                Instant processing with multi-modal AI pipeline
              </p>
            </div>

            <div className="bg-black/30 rounded-2xl p-6 border border-pink-500/20">
              <div className="w-12 h-12 bg-pink-500 rounded-lg flex items-center justify-center mb-4">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <h3 className="text-xl font-bold mb-2">High Accuracy</h3>
              <p className="text-gray-400">
                Claude-level understanding prevents misclassification
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Stats */}
      <section className="px-6 py-16">
        <div className="max-w-4xl mx-auto">
          <div className="bg-gradient-to-r from-cyan-500/10 to-purple-500/10 rounded-2xl p-8 border border-white/10">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
              <div>
                <div className="text-3xl font-bold text-cyan-400 mb-2">80+</div>
                <div className="text-gray-400 text-sm">Object Classes</div>
              </div>
              <div>
                <div className="text-3xl font-bold text-purple-400 mb-2">95%+</div>
                <div className="text-gray-400 text-sm">Accuracy</div>
              </div>
              <div>
                <div className="text-3xl font-bold text-pink-400 mb-2">&lt;100ms</div>
                <div className="text-gray-400 text-sm">Response Time</div>
              </div>
              <div>
                <div className="text-3xl font-bold text-yellow-400 mb-2">24/7</div>
                <div className="text-gray-400 text-sm">Online</div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

export default SimpleLandingPage;