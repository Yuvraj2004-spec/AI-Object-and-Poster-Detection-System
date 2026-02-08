/**
 * High-Accuracy Detection Enhancement
 * Adds advanced detection capabilities to the UI
 */

class HighAccuracyDetection {
    constructor() {
        this.apiEndpoint = '/api/detect/high-accuracy';
        this.isProcessing = false;
        this.init();
    }
    
    init() {
        this.addHighAccuracyControls();
        this.enhanceDetectionButton();
        this.loadModelInfo();
    }
    
    addHighAccuracyControls() {
        // Find the controls section
        const controls = document.querySelector('.detection-controls');
        if (!controls) return;
        
        // Add ensemble toggle
        const ensembleControl = document.createElement('div');
        ensembleControl.className = 'control-group';
        ensembleControl.innerHTML = `
            <label class="checkbox-label">
                <input type="checkbox" id="useEnsemble" checked>
                <span class="checkmark"></span>
                <span class="label-text">🎯 Ensemble Detection (Higher Accuracy)</span>
            </label>
            <small class="control-hint">Use multiple models for better results</small>
        `;
        controls.appendChild(ensembleControl);
        
        // Add multiscale toggle
        const multiscaleControl = document.createElement('div');
        multiscaleControl.className = 'control-group';
        multiscaleControl.innerHTML = `
            <label class="checkbox-label">
                <input type="checkbox" id="useMultiscale" checked>
                <span class="checkmark"></span>
                <span class="label-text">🔍 Multi-Scale Detection</span>
            </label>
            <small class="control-hint">Detect objects at different scales</small>
        `;
        controls.appendChild(multiscaleControl);
        
        // Add accuracy mode selector
        const accuracyModeControl = document.createElement('div');
        accuracyModeControl.className = 'control-group';
        accuracyModeControl.innerHTML = `
            <label for="accuracyMode">Detection Mode:</label>
            <select id="accuracyMode" class="mode-select">
                <option value="maximum">🎯 Maximum Accuracy (Slower)</option>
                <option value="balanced" selected>⚡ Balanced (Recommended)</option>
                <option value="fast">🚀 Fast (Lower Accuracy)</option>
            </select>
            <small class="control-hint">Choose speed vs accuracy tradeoff</small>
        `;
        controls.appendChild(accuracyModeControl);
        
        // Update confidence threshold based on mode
        document.getElementById('accuracyMode').addEventListener('change', (e) => {
            this.updateModeSettings(e.target.value);
        });
    }
    
    updateModeSettings(mode) {
        const confidenceSlider = document.getElementById('confidence');
        const confidenceValue = document.getElementById('confidenceValue');
        const useEnsemble = document.getElementById('useEnsemble');
        const useMultiscale = document.getElementById('useMultiscale');
        
        switch(mode) {
            case 'maximum':
                confidenceSlider.value = '0.15';
                confidenceValue.textContent = '0.15';
                useEnsemble.checked = true;
                useMultiscale.checked = true;
                break;
            case 'balanced':
                confidenceSlider.value = '0.25';
                confidenceValue.textContent = '0.25';
                useEnsemble.checked = true;
                useMultiscale.checked = false;
                break;
            case 'fast':
                confidenceSlider.value = '0.35';
                confidenceValue.textContent = '0.35';
                useEnsemble.checked = false;
                useMultiscale.checked = false;
                break;
        }
    }
    
    enhanceDetectionButton() {
        // Don't override - the existing button works fine
        // Just add event listener if high-accuracy mode is enabled
        const analyzeBtn = document.getElementById('analyzeBtn');
        if (!analyzeBtn) return;
        
        console.log('High-accuracy detection features loaded');
    }
    
    async performHighAccuracyDetection() {
        if (this.isProcessing) return;
        
        const fileInput = document.getElementById('fileInput');
        if (!fileInput.files || fileInput.files.length === 0) {
            this.showNotification('Please select an image first', 'warning');
            return;
        }
        
        this.isProcessing = true;
        const startTime = Date.now();
        
        try {
            // Get settings
            const confidence = document.getElementById('confidence').value;
            const useEnsemble = document.getElementById('useEnsemble')?.checked ?? true;
            const useMultiscale = document.getElementById('useMultiscale')?.checked ?? true;
            
            // Show progress
            this.showProgressIndicator('Performing high-accuracy detection...');
            
            // Prepare form data
            const formData = new FormData();
            formData.append('image', fileInput.files[0]);
            formData.append('confidence_threshold', confidence);
            formData.append('use_ensemble', useEnsemble);
            formData.append('use_multiscale', useMultiscale);
            formData.append('save_result', true);
            
            // Call API
            const response = await fetch(this.apiEndpoint, {
                method: 'POST',
                body: formData
            });
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            const result = await response.json();
            
            if (result.success) {
                const elapsed = Date.now() - startTime;
                this.displayResults(result, elapsed);
                this.showNotification(
                    `✅ Detection complete: ${result.statistics.total_detections} objects found in ${elapsed}ms`,
                    'success'
                );
            } else {
                throw new Error(result.error || 'Detection failed');
            }
            
        } catch (error) {
            console.error('Detection error:', error);
            this.showNotification(`❌ Detection failed: ${error.message}`, 'error');
        } finally {
            this.isProcessing = false;
            this.hideProgressIndicator();
        }
    }
    
    displayResults(result, elapsedTime) {
        const resultsSection = document.getElementById('resultsSection');
        if (!resultsSection) return;
        
        resultsSection.style.display = 'block';
        
        // Create comprehensive results display
        const html = `
            <div class="results-container enhanced">
                <div class="results-header">
                    <h2>🎯 High-Accuracy Detection Results</h2>
                    <div class="detection-badge">${result.statistics.total_detections} Objects Detected</div>
                </div>
                
                <div class="results-stats enhanced-stats">
                    <div class="stat-card primary">
                        <div class="stat-icon">🎯</div>
                        <div class="stat-content">
                            <div class="stat-value">${result.statistics.total_detections}</div>
                            <div class="stat-label">Total Detections</div>
                        </div>
                    </div>
                    
                    <div class="stat-card success">
                        <div class="stat-icon">📊</div>
                        <div class="stat-content">
                            <div class="stat-value">${(result.statistics.avg_confidence * 100).toFixed(1)}%</div>
                            <div class="stat-label">Avg Confidence</div>
                        </div>
                    </div>
                    
                    <div class="stat-card info">
                        <div class="stat-icon">⚡</div>
                        <div class="stat-content">
                            <div class="stat-value">${result.statistics.processing_time_ms.toFixed(0)}ms</div>
                            <div class="stat-label">Processing Time</div>
                        </div>
                    </div>
                    
                    <div class="stat-card warning">
                        <div class="stat-icon">🏷️</div>
                        <div class="stat-content">
                            <div class="stat-value">${result.statistics.unique_classes}</div>
                            <div class="stat-label">Object Types</div>
                        </div>
                    </div>
                </div>
                
                <div class="model-info">
                    <h3>🤖 Model Information</h3>
                    <div class="info-grid">
                        <div class="info-item">
                            <span class="info-label">Models Used:</span>
                            <span class="info-value">${result.model_info.num_models}</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Ensemble:</span>
                            <span class="info-value">${result.settings.use_ensemble ? '✅ Enabled' : '❌ Disabled'}</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Multi-Scale:</span>
                            <span class="info-value">${result.settings.use_multiscale ? '✅ Enabled' : '❌ Disabled'}</span>
                        </div>
                        <div class="info-item">
                            <span class="info-label">Confidence Threshold:</span>
                            <span class="info-value">${result.settings.confidence_threshold}</span>
                        </div>
                    </div>
                </div>
                
                <div class="detections-list">
                    <h3>📋 Detected Objects</h3>
                    <div class="class-breakdown">
                        ${this.renderClassBreakdown(result.statistics.class_counts)}
                    </div>
                    <div class="detailed-detections">
                        ${this.renderDetailedDetections(result.detections)}
                    </div>
                </div>
            </div>
        `;
        
        resultsSection.innerHTML = html;
    }
    
    renderClassBreakdown(classCounts) {
        return Object.entries(classCounts)
            .sort((a, b) => b[1] - a[1])
            .map(([className, count]) => `
                <div class="class-item">
                    <span class="class-name">${className}</span>
                    <span class="class-count">${count}</span>
                </div>
            `).join('');
    }
    
    renderDetailedDetections(detections) {
        return detections
            .sort((a, b) => b.confidence - a.confidence)
            .slice(0, 20)  // Show top 20
            .map((det, idx) => `
                <div class="detection-item">
                    <div class="detection-number">#${idx + 1}</div>
                    <div class="detection-details">
                        <div class="detection-name">${det.class_name}</div>
                        <div class="detection-meta">
                            <span class="confidence-badge ${this.getConfidenceClass(det.confidence)}">
                                ${(det.confidence * 100).toFixed(1)}%
                            </span>
                            <span class="detection-size">
                                ${Math.round(det.area)} px²
                            </span>
                        </div>
                    </div>
                </div>
            `).join('');
    }
    
    getConfidenceClass(confidence) {
        if (confidence >= 0.8) return 'high';
        if (confidence >= 0.5) return 'medium';
        return 'low';
    }
    
    async loadModelInfo() {
        try {
            const response = await fetch('/api/detect/models-info');
            if (response.ok) {
                const data = await response.json();
                console.log('Model info loaded:', data);
            }
        } catch (error) {
            console.warn('Could not load model info:', error);
        }
    }
    
    showProgressIndicator(message) {
        const indicator = document.createElement('div');
        indicator.id = 'progressIndicator';
        indicator.className = 'progress-indicator';
        indicator.innerHTML = `
            <div class="progress-content">
                <div class="spinner"></div>
                <div class="progress-message">${message}</div>
            </div>
        `;
        document.body.appendChild(indicator);
    }
    
    hideProgressIndicator() {
        const indicator = document.getElementById('progressIndicator');
        if (indicator) {
            indicator.remove();
        }
    }
    
    showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.textContent = message;
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.classList.add('show');
        }, 100);
        
        setTimeout(() => {
            notification.classList.remove('show');
            setTimeout(() => notification.remove(), 300);
        }, 4000);
    }
}

// Initialize when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        window.highAccuracyDetection = new HighAccuracyDetection();
    });
} else {
    window.highAccuracyDetection = new HighAccuracyDetection();
}
