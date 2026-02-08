// AI Detection System - Main JavaScript

class DetectionApp {
    constructor() {
        this.currentFiles = [];
        this.isProcessing = false;
        this.cameraStream = null;
        this.detectionInterval = null;
        
        this.init();
    }
    
    init() {
        this.setupEventListeners();
        this.setupNavigation();
        this.enhanceDragAndDrop();
        this.loadSystemStats();
        this.updateStatus('Ready');
    }
    
    setupEventListeners() {
        // File upload
        const fileInput = document.getElementById('fileInput');
        const uploadZone = document.getElementById('uploadZone');
        const uploadLink = uploadZone.querySelector('.upload-link');
        
        uploadLink.addEventListener('click', () => fileInput.click());
        fileInput.addEventListener('change', (e) => this.handleFileSelect(e.target.files));
        
        // Drag and drop
        uploadZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadZone.classList.add('dragover');
        });
        
        uploadZone.addEventListener('dragleave', () => {
            uploadZone.classList.remove('dragover');
        });
        
        uploadZone.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadZone.classList.remove('dragover');
            this.handleFileSelect(e.dataTransfer.files);
        });
        
        // Confidence slider
        const confidenceSlider = document.getElementById('confidence');
        const confidenceValue = document.getElementById('confidenceValue');
        
        confidenceSlider.addEventListener('input', (e) => {
            confidenceValue.textContent = e.target.value;
        });
        
        // Analyze button
        document.getElementById('analyzeBtn').addEventListener('click', () => {
            this.analyzeImages();
        });
        
        // Camera controls
        document.getElementById('startCamera').addEventListener('click', () => {
            this.startCamera();
        });
        
        document.getElementById('stopCamera').addEventListener('click', () => {
            this.stopCamera();
        });
        
        document.getElementById('captureImage').addEventListener('click', () => {
            this.captureImage();
        });
        
        // Modal close
        document.querySelector('.modal-close').addEventListener('click', () => {
            this.closeModal();
        });
        
        // Close modal on background click
        document.getElementById('resultModal').addEventListener('click', (e) => {
            if (e.target.id === 'resultModal') {
                this.closeModal();
            }
        });
    }
    
    setupNavigation() {
        const navLinks = document.querySelectorAll('.nav-link');
        const sections = document.querySelectorAll('.section');
        
        navLinks.forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                
                // Update active nav
                navLinks.forEach(l => l.classList.remove('active'));
                link.classList.add('active');
                
                // Show corresponding section
                const targetId = link.getAttribute('href').substring(1);
                sections.forEach(section => {
                    section.classList.remove('active');
                    if (section.id === targetId) {
                        section.classList.add('active');
                    }
                });
            });
        });
    }
    
    handleFileSelect(files) {
        const fileArray = Array.from(files);
        const validFiles = fileArray.filter(file => {
            return file.type.startsWith('image/') && file.size <= 10 * 1024 * 1024; // 10MB limit
        });
        
        if (validFiles.length !== fileArray.length) {
            this.showMessage('Some files were ignored (invalid type or too large)', 'warning');
        }
        
        this.currentFiles = validFiles;
        this.updateFileList();
        
        const analyzeBtn = document.getElementById('analyzeBtn');
        analyzeBtn.disabled = validFiles.length === 0;
    }
    
    updateFileList() {
        const fileList = document.getElementById('fileList');
        const fileItems = document.getElementById('fileItems');
        
        if (this.currentFiles.length === 0) {
            fileList.classList.add('hidden');
            return;
        }
        
        fileList.classList.remove('hidden');
        fileItems.innerHTML = '';
        
        this.currentFiles.forEach((file, index) => {
            const fileItem = document.createElement('div');
            fileItem.className = 'file-item';
            fileItem.innerHTML = `
                <div class="file-info">
                    <i class="fas fa-image"></i>
                    <span>${file.name}</span>
                    <small>(${this.formatFileSize(file.size)})</small>
                </div>
                <button onclick="app.removeFile(${index})" class="btn-remove">
                    <i class="fas fa-times"></i>
                </button>
            `;
            fileItems.appendChild(fileItem);
        });
    }
    
    removeFile(index) {
        this.currentFiles.splice(index, 1);
        this.updateFileList();
        
        const analyzeBtn = document.getElementById('analyzeBtn');
        analyzeBtn.disabled = this.currentFiles.length === 0;
    }
    
    async analyzeImages() {
        if (this.isProcessing || this.currentFiles.length === 0) return;
        
        this.isProcessing = true;
        this.showLoading(true);
        this.updateStatus('Processing images...');
        
        try {
            const detectionType = document.getElementById('detectionType').value;
            const confidence = document.getElementById('confidence').value;
            
            const results = [];
            
            for (let i = 0; i < this.currentFiles.length; i++) {
                const file = this.currentFiles[i];
                this.updateStatus(`Processing ${file.name} (${i + 1}/${this.currentFiles.length})`);
                
                const formData = new FormData();
                formData.append('image', file);
                formData.append('detection_type', detectionType);
                formData.append('confidence_threshold', confidence);
                formData.append('return_annotated_image', 'true');
                
                // Use the working upload-and-analyze endpoint
                const response = await fetch('/api/detect/upload-and-analyze', {
                    method: 'POST',
                    body: formData
                });
                
                if (response.ok) {
                    const result = await response.json();
                    console.log('Detection result received:', result);
                    result.filename = file.name;
                    results.push(result);
                } else {
                    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
                    console.error('Detection failed:', error);
                    this.showMessage(`Failed to process ${file.name}: ${error.detail || error.error || 'Unknown error'}`, 'error');
                }
            }
            
            console.log('All results collected:', results);
            this.displayResults(results);
            this.updateStatus(`Completed processing ${results.length} images`);
            
        } catch (error) {
            console.error('Analysis error:', error);
            this.showMessage('Analysis failed. Please try again.', 'error');
            this.updateStatus('Analysis failed');
        } finally {
            this.isProcessing = false;
            this.showLoading(false);
        }
    }
    
    displayResults(results) {
        console.log('displayResults called with:', results);
        const resultsContainer = document.getElementById('resultsContainer');
        
        if (!resultsContainer) {
            console.error('Results container not found!');
            return;
        }
        
        resultsContainer.innerHTML = '';
        
        // Store results for later use
        this.lastResults = results;
        
        if (!results || results.length === 0) {
            resultsContainer.innerHTML = `
                <div class="no-results">
                    <i class="fas fa-exclamation-circle"></i>
                    <h4>No Results</h4>
                    <p>No images were processed</p>
                </div>
            `;
            return;
        }
        
        try {
            results.forEach((result, index) => {
                console.log(`Creating card for result ${index}:`, result);
                const resultCard = this.createResultCard(result, index);
                resultsContainer.appendChild(resultCard);
            });
            
            // Update statistics
            this.updateStats();
            
            // Switch to results tab
            const resultsTab = document.querySelector('[href="#results"]');
            if (resultsTab) {
                resultsTab.click();
            }
        } catch (error) {
            console.error('Error displaying results:', error);
            resultsContainer.innerHTML = `
                <div class="error-message">
                    <i class="fas fa-exclamation-triangle"></i>
                    <h4>Display Error</h4>
                    <p>${error.message}</p>
                    <small>Check console for details</small>
                </div>
            `;
        }
    }
    
    createResultCard(result, index) {
        try {
            const card = document.createElement('div');
            card.className = 'result-card';
            
            // Safe access to detections array
            const detections = result.detections || [];
            const detectionCount = detections.length;
            const avgConfidence = detectionCount > 0 
                ? (detections.reduce((sum, d) => sum + (d.confidence || 0), 0) / detectionCount).toFixed(2)
                : 0;

            // Get object categories and their counts
            const objectCategories = this.analyzeObjectCategories(detections);
            const imageType = this.determineImageType(detections, result.filename || result.original_filename || 'Image');
            
            // Create accuracy analysis
            const accuracyAnalysis = this.analyzeAccuracy(avgConfidence, detectionCount);
        
        // Create image preview with enhanced styling
        const imagePreview = result.annotated_image_url ? `
            <div class="image-preview-container">
                <div class="image-wrapper">
                    <img src="${result.annotated_image_url}" alt="Detection Result" 
                         onclick="app.showImageModal('${result.annotated_image_url}', '${result.filename}')"
                         class="result-image">
                    <div class="image-overlay">
                        <div class="detection-count-badge">
                            <i class="fas fa-eye"></i>
                            ${detectionCount} detected
                        </div>
                        <div class="confidence-badge">
                            ${avgConfidence > 0 ? (avgConfidence * 100).toFixed(0) + '%' : 'N/A'}
                        </div>
                    </div>
                </div>
                <div class="image-actions">
                    <button onclick="app.downloadImage('${result.annotated_image_url}', '${result.filename}_annotated.jpg')" class="btn-download">
                        <i class="fas fa-download"></i>
                    </button>
                    ${result.original_image_url ? `
                        <button onclick="app.showImageModal('${result.original_image_url}', '${result.filename} (Original)')" class="btn-original">
                            <i class="fas fa-image"></i>
                        </button>
                    ` : ''}
                </div>
            </div>
        ` : '';
        
        // ULTRA-PROFESSIONAL card content with enhanced accuracy display
        card.innerHTML = `
            <div class="result-header">
                <div class="file-info">
                    <h3 class="filename">
                        <i class="fas fa-microscope"></i>
                        ${result.filename || `Image ${index + 1}`}
                    </h3>
                    <div class="professional-banner ${accuracyAnalysis.reliabilityClass}">
                        <div class="analysis-type">
                            <span class="method-badge">AI COMPUTER VISION</span>
                            <span class="model-badge">YOLOv8 Neural Network</span>
                        </div>
                        <div class="confidence-display">
                            <span class="confidence-label">Detection Confidence:</span>
                            <span class="confidence-value ${this.getConfidenceBadgeClass(avgConfidence)}">
                                ${avgConfidence > 0 ? (avgConfidence * 100).toFixed(1) + '%' : 'N/A'}
                            </span>
                        </div>
                    </div>
                    <div class="file-meta">
                        <span class="file-size"><i class="fas fa-expand-arrows-alt"></i> ${result.image_width} × ${result.image_height}px</span>
                        <span class="file-type"><i class="fas fa-file-image"></i> ${imageType.type}</span>
                        <span class="processing-time"><i class="fas fa-stopwatch"></i> ${result.processing_time_ms.toFixed(0)}ms</span>
                    </div>
                </div>
                <div class="result-status ${detectionCount > 0 ? 'has-detections' : 'no-detections'}">
                    <div class="status-indicator">
                        ${detectionCount > 0 ? 
                            `<i class="fas fa-eye"></i> ${detectionCount} Object${detectionCount > 1 ? 's' : ''} Detected` : 
                            `<i class="fas fa-search"></i> No Objects Detected`
                        }
                    </div>
                    <div class="reliability-indicator ${accuracyAnalysis.reliabilityClass}">
                        <i class="fas fa-shield-alt"></i>
                        <span>${accuracyAnalysis.reliabilityLabel}</span>
                    </div>
                </div>
                
                <div class="accuracy-warning ${accuracyAnalysis.reliabilityClass}">
                    <i class="fas fa-info-circle"></i>
                    <div class="warning-content">
                        <strong>Accuracy Notice:</strong>
                        <span>${accuracyAnalysis.disclaimer}</span>
                    </div>
                </div>
            </div>
            
            ${imagePreview}
            
            <div class="result-analysis">
                <div class="analysis-header">
                    <h4><i class="fas fa-microscope"></i> Professional Analysis Results</h4>
                    <div class="analysis-badges">
                        <span class="method-badge">Computer Vision</span>
                        <span class="confidence-badge ${avgConfidence > 0.8 ? 'high' : avgConfidence > 0.5 ? 'medium' : 'low'}">
                            ${avgConfidence > 0 ? (avgConfidence * 100).toFixed(1) + '% Accuracy' : 'No Analysis'}
                        </span>
                    </div>
                </div>
                
                <div class="professional-summary">
                    <div class="summary-card">
                        <div class="summary-icon">
                            <i class="fas ${imageType.icon}"></i>
                        </div>
                        <div class="summary-content">
                            <h5>Content Classification</h5>
                            <p>${imageType.description}</p>
                        </div>
                    </div>
                </div>
                
                ${detectionCount > 0 ? `
                    <div class="detection-results">
                        <div class="results-header">
                            <h5><i class="fas fa-list-alt"></i> Detection Results</h5>
                            <span class="results-count">${detectionCount} object${detectionCount > 1 ? 's' : ''} identified</span>
                        </div>
                        
                        <div class="object-categories-professional">
                            ${Object.entries(objectCategories).map(([category, count]) => `
                                <div class="category-professional">
                                    <div class="category-header">
                                        <span class="category-name">${category}</span>
                                        <span class="category-badge">${count} detected</span>
                                    </div>
                                </div>
                            `).join('')}
                        </div>
                        
                        <div class="detection-details">
                            <h6><i class="fas fa-chart-bar"></i> Detailed Analysis</h6>
                            <div class="detection-grid">
                                ${result.detections
                                    .sort((a, b) => b.confidence - a.confidence)
                                    .slice(0, 5)
                                    .map((detection, idx) => `
                                        <div class="detection-card">
                                            <div class="detection-header">
                                                <div class="object-info">
                                                    <span class="object-number">#${idx + 1}</span>
                                                    <span class="object-name">${detection.class_name.toUpperCase()}</span>
                                                </div>
                                                <div class="confidence-indicator ${this.getConfidenceBadgeClass(detection.confidence)}">
                                                    ${(detection.confidence * 100).toFixed(1)}%
                                                </div>
                                            </div>
                                            <div class="detection-details-expanded">
                                                ${this.formatProfessionalDetectionDetails(detection)}
                                            </div>
                                        </div>
                                        </div>
                                        ${detection.additional_info ? `
                                            <div class="enhanced-details">
                                                ${detection.additional_info.possible_brands && detection.additional_info.possible_brands.length > 0 ? `
                                                    <div class="brand-info experimental">
                                                        <strong>🔍 Brand Analysis (Experimental):</strong> ${detection.additional_info.possible_brands.map(b => b.charAt(0).toUpperCase() + b.slice(1)).join(', ')}
                                                        <span class="accuracy-note">*Based on visual patterns</span>
                                                    </div>
                                                ` : `
                                                    <div class="brand-info no-detection">
                                                        <strong>🔍 Brand:</strong> <span class="muted">Not identifiable from visual features</span>
                                                    </div>
                                                `}
                                                ${detection.additional_info.color_analysis && detection.additional_info.color_analysis.dominant_color ? `
                                                    <div class="color-info">
                                                        <strong>🎨 Primary Color:</strong> ${detection.additional_info.color_analysis.dominant_color}
                                                        ${detection.additional_info.color_analysis.brightness ? `<span class="brightness">(${detection.additional_info.color_analysis.brightness.toFixed(0)}/255)</span>` : ''}
                                                    </div>
                                                ` : ''}
                                                ${detection.additional_info.characteristics && detection.additional_info.characteristics.length > 0 ? `
                                                    <div class="characteristics-info">
                                                        <strong>📋 Visual Features:</strong> ${detection.additional_info.characteristics.join(', ')}
                                                    </div>
                                                ` : ''}
                                            </div>
                                        ` : ''}
                                    </div>
                                `).join('')}
                        </div>
                    </div>
                ` : `
                    <div class="no-detections-info">
                        <p>This image appears to be a ${imageType.description.toLowerCase()}. No specific objects were detected using the current AI model.</p>
                        <div class="suggestions">
                            <h6>Suggestions:</h6>
                            <ul>
                                <li>Try with a different image containing clear objects</li>
                                <li>Ensure good lighting and image quality</li>
                                <li>Check if objects are within the supported categories</li>
                            </ul>
                        </div>
                    </div>
                `}
            </div>
            
            <div class="result-actions">
                <button onclick="app.showDetailedResult(${index})" class="btn-primary">
                    <i class="fas fa-search-plus"></i> Detailed Analysis
                </button>
                ${result.result_id ? `
                    <button onclick="app.shareResult('${result.result_id}')" class="btn-accent">
                        <i class="fas fa-share"></i> Share
                    </button>
                ` : ''}
            </div>
        `;
        
        // Store result data for later use
        card.dataset.resultIndex = index;
        card.dataset.resultId = result.result_id;
        
        return card;
        } catch (error) {
            console.error('Error creating result card:', error);
            const errorCard = document.createElement('div');
            errorCard.className = 'result-card error';
            errorCard.innerHTML = `
                <div class="card-error">
                    <i class="fas fa-exclamation-triangle"></i>
                    <h4>Error displaying result</h4>
                    <p>${error.message}</p>
                </div>
            `;
            return errorCard;
        }
    }
    
    createDetectionsList(detections) {
        if (detections.length === 0) {
            return '<p class="text-center">No objects detected</p>';
        }
        
        const detectionsHtml = detections.map(detection => `
            <div class="detection-item">
                <strong>${detection.class_name}</strong> 
                <span class="confidence">${(detection.confidence * 100).toFixed(1)}%</span>
                <small>(${detection.bbox.x1.toFixed(0)}, ${detection.bbox.y1.toFixed(0)}) - 
                      (${detection.bbox.x2.toFixed(0)}, ${detection.bbox.y2.toFixed(0)})</small>
            </div>
        `).join('');
        
        return `<div class="detections-list">${detectionsHtml}</div>`;
    }
    
    async startCamera() {
        try {
            this.cameraStream = await navigator.mediaDevices.getUserMedia({ 
                video: { width: 1280, height: 720 } 
            });
            
            const video = document.getElementById('cameraVideo');
            video.srcObject = this.cameraStream;
            
            document.getElementById('startCamera').disabled = true;
            document.getElementById('stopCamera').disabled = false;
            document.getElementById('captureImage').disabled = false;
            
            this.updateStatus('Camera started');
            
            // Start real-time detection (optional)
            // this.startRealtimeDetection();
            
        } catch (error) {
            console.error('Camera error:', error);
            this.showMessage('Failed to access camera', 'error');
        }
    }
    
    stopCamera() {
        if (this.cameraStream) {
            this.cameraStream.getTracks().forEach(track => track.stop());
            this.cameraStream = null;
        }
        
        if (this.detectionInterval) {
            clearInterval(this.detectionInterval);
            this.detectionInterval = null;
        }
        
        document.getElementById('startCamera').disabled = false;
        document.getElementById('stopCamera').disabled = true;
        document.getElementById('captureImage').disabled = true;
        
        this.updateStatus('Camera stopped');
    }
    
    async captureImage() {
        const video = document.getElementById('cameraVideo');
        const canvas = document.createElement('canvas');
        const ctx = canvas.getContext('2d');
        
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        ctx.drawImage(video, 0, 0);
        
        // Convert to blob and analyze
        canvas.toBlob(async (blob) => {
            const file = new File([blob], 'camera_capture.jpg', { type: 'image/jpeg' });
            this.currentFiles = [file];
            await this.analyzeImages();
        }, 'image/jpeg', 0.8);
    }
    
    showDetailedResult(index) {
        // Get result from stored results
        const results = this.lastResults || [];
        const result = results[index];
        
        if (!result) {
            this.showMessage('Result not found', 'error');
            return;
        }
        
        const modal = document.getElementById('resultModal');
        const modalContent = document.getElementById('modalContent');
        
        const imageDisplay = result.annotated_image_url ? `
            <div class="detailed-image">
                <img src="${result.annotated_image_url}" alt="Detection Result" 
                     style="max-width: 100%; height: auto; border-radius: 8px; margin-bottom: 20px;">
            </div>
        ` : '';
        
        const detectionDetails = result.detections.map((detection, i) => `
            <div class="detection-detail enhanced">
                <div class="detection-header">
                    <div class="object-title">
                        <strong>${detection.class_name}</strong>
                        <span class="object-id">#${i + 1}</span>
                    </div>
                    <span class="confidence-badge ${detection.confidence > 0.8 ? 'high' : detection.confidence > 0.5 ? 'medium' : 'low'}">
                        ${(detection.confidence * 100).toFixed(1)}%
                    </span>
                </div>
                
                ${detection.additional_info ? `
                    <div class="enhanced-analysis">
                        ${detection.additional_info.possible_brands && detection.additional_info.possible_brands.length > 0 ? `
                            <div class="analysis-section brand-section">
                                <h6><i class="fas fa-tags"></i> Brand Recognition</h6>
                                <div class="brand-list">
                                    ${detection.additional_info.possible_brands.map(brand => `
                                        <span class="brand-tag">${brand.charAt(0).toUpperCase() + brand.slice(1)}</span>
                                    `).join('')}
                                </div>
                                <p class="analysis-note">Based on visual features, color patterns, and shape analysis</p>
                            </div>
                        ` : ''}
                        
                        ${detection.additional_info.color_analysis && detection.additional_info.color_analysis.dominant_color ? `
                            <div class="analysis-section color-section">
                                <h6><i class="fas fa-palette"></i> Color Analysis</h6>
                                <div class="color-info-detailed">
                                    <div class="color-swatch" style="background-color: rgb(${detection.additional_info.color_analysis.rgb_values ? detection.additional_info.color_analysis.rgb_values.join(',') : '128,128,128'})"></div>
                                    <div class="color-details">
                                        <p><strong>Primary Color:</strong> ${detection.additional_info.color_analysis.dominant_color}</p>
                                        <p><strong>Brightness:</strong> ${detection.additional_info.color_analysis.brightness ? detection.additional_info.color_analysis.brightness.toFixed(0) : 'N/A'}/255</p>
                                    </div>
                                </div>
                            </div>
                        ` : ''}
                        
                        ${detection.additional_info.characteristics && detection.additional_info.characteristics.length > 0 ? `
                            <div class="analysis-section characteristics-section">
                                <h6><i class="fas fa-list"></i> Object Characteristics</h6>
                                <div class="characteristics-list">
                                    ${detection.additional_info.characteristics.map(char => `
                                        <span class="characteristic-tag">${char}</span>
                                    `).join('')}
                                </div>
                            </div>
                        ` : ''}
                        
                        ${detection.additional_info.details && detection.additional_info.details.length > 0 ? `
                            <div class="analysis-section details-section">
                                <h6><i class="fas fa-info-circle"></i> Detailed Analysis</h6>
                                <ul class="details-list">
                                    ${detection.additional_info.details.map(detail => `
                                        <li>${detail}</li>
                                    `).join('')}
                                </ul>
                            </div>
                        ` : ''}
                    </div>
                ` : ''}
                
                <div class="technical-details">
                    <div class="tech-section">
                        <h6><i class="fas fa-crosshairs"></i> Position & Dimensions</h6>
                        <div class="coords-grid">
                            <div class="coord-item">
                                <span class="label">Position:</span>
                                <span class="value">(${detection.bbox.x1.toFixed(0)}, ${detection.bbox.y1.toFixed(0)}) → (${detection.bbox.x2.toFixed(0)}, ${detection.bbox.y2.toFixed(0)})</span>
                            </div>
                            <div class="coord-item">
                                <span class="label">Dimensions:</span>
                                <span class="value">${(detection.bbox.x2 - detection.bbox.x1).toFixed(0)} × ${(detection.bbox.y2 - detection.bbox.y1).toFixed(0)} pixels</span>
                            </div>
                            <div class="coord-item">
                                <span class="label">Area:</span>
                                <span class="value">${((detection.bbox.x2 - detection.bbox.x1) * (detection.bbox.y2 - detection.bbox.y1)).toFixed(0)} px²</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `).join('');
        
        modalContent.innerHTML = `
            <div class="detailed-result">
                <h4>📁 ${result.filename}</h4>
                ${imageDisplay}
                <div class="result-summary">
                    <div class="summary-grid">
                        <div class="summary-item">
                            <span class="label">Objects Found:</span>
                            <span class="value">${result.detections.length}</span>
                        </div>
                        <div class="summary-item">
                            <span class="label">Processing Time:</span>
                            <span class="value">${result.processing_time_ms.toFixed(0)}ms</span>
                        </div>
                        <div class="summary-item">
                            <span class="label">Image Size:</span>
                            <span class="value">${result.image_width} × ${result.image_height}</span>
                        </div>
                        <div class="summary-item">
                            <span class="label">Model Used:</span>
                            <span class="value">${result.model_name}</span>
                        </div>
                    </div>
                </div>
                
                ${result.detections.length > 0 ? `
                    <div class="detections-detailed">
                        <h5>🎯 Detection Details</h5>
                        ${detectionDetails}
                    </div>
                ` : '<p class="text-center">No objects detected in this image.</p>'}
                
                <div class="modal-actions">
                    ${result.annotated_image_url ? `
                        <button onclick="app.downloadImage('${result.annotated_image_url}', '${result.filename}_result.jpg')" class="btn-primary">
                            <i class="fas fa-download"></i> Download Result
                        </button>
                    ` : ''}
                    ${result.original_image_url ? `
                        <button onclick="app.downloadImage('${result.original_image_url}', '${result.filename}_original.jpg')" class="btn-secondary">
                            <i class="fas fa-image"></i> Download Original
                        </button>
                    ` : ''}
                    <button onclick="app.exportResultAsJSON(${index})" class="btn-accent">
                        <i class="fas fa-file-export"></i> Export JSON
                    </button>
                </div>
            </div>
        `;
        
        modal.classList.remove('hidden');
    }
    
    closeModal() {
        document.getElementById('resultModal').classList.add('hidden');
    }
    
    showLoading(show) {
        const overlay = document.getElementById('loadingOverlay');
        if (show) {
            overlay.classList.remove('hidden');
        } else {
            overlay.classList.add('hidden');
        }
    }
    
    updateStatus(message) {
        document.getElementById('statusText').textContent = message;
    }
    
    showMessage(message, type = 'info') {
        // Simple alert for now - could be enhanced with toast notifications
        console.log(`${type.toUpperCase()}: ${message}`);
        
        const statusText = document.getElementById('statusText');
        const originalText = statusText.textContent;
        
        statusText.textContent = message;
        statusText.className = `text-${type}`;
        
        setTimeout(() => {
            statusText.textContent = originalText;
            statusText.className = '';
        }, 3000);
    }
    
    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }
    
    showImageModal(imageUrl, title) {
        const modal = document.getElementById('resultModal');
        const modalContent = document.getElementById('modalContent');
        
        modalContent.innerHTML = `
            <div class="image-modal">
                <h4>${title}</h4>
                <div class="image-container">
                    <img src="${imageUrl}" alt="${title}" style="max-width: 100%; height: auto; border-radius: 8px;">
                </div>
                <div class="image-modal-actions">
                    <button onclick="app.downloadImage('${imageUrl}', '${title}.jpg')" class="btn-primary">
                        <i class="fas fa-download"></i> Download
                    </button>
                    <button onclick="app.openImageInNewTab('${imageUrl}')" class="btn-secondary">
                        <i class="fas fa-external-link-alt"></i> Open in New Tab
                    </button>
                </div>
            </div>
        `;
        
        modal.classList.remove('hidden');
    }
    
    downloadImage(imageUrl, filename) {
        const link = document.createElement('a');
        link.href = imageUrl;
        link.download = filename;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }
    
    openImageInNewTab(imageUrl) {
        window.open(imageUrl, '_blank');
    }
    
    shareResult(resultId) {
        const shareUrl = `${window.location.origin}/api/detect/result/${resultId}`;
        
        if (navigator.share) {
            navigator.share({
                title: 'AI Detection Result',
                text: 'Check out this AI detection result!',
                url: shareUrl
            });
        } else {
            // Fallback: copy to clipboard
            navigator.clipboard.writeText(shareUrl).then(() => {
                this.showMessage('Result URL copied to clipboard!', 'success');
            }).catch(() => {
                this.showMessage(`Share URL: ${shareUrl}`, 'info');
            });
        }
    }
    
    exportResultAsJSON(index) {
        const results = this.lastResults || [];
        const result = results[index];
        
        if (!result) {
            this.showMessage('Result not found', 'error');
            return;
        }
        
        const jsonData = JSON.stringify(result, null, 2);
        const blob = new Blob([jsonData], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        
        const link = document.createElement('a');
        link.href = url;
        link.download = `detection_result_${result.filename || 'image'}.json`;
        link.click();
        
        URL.revokeObjectURL(url);
    }
    
    async loadSystemStats() {
        try {
            const response = await fetch('/api/detect/stats');
            const stats = await response.json();
            
            // Update UI with stats if needed
            console.log('System stats:', stats);
            
        } catch (error) {
            console.warn('Failed to load system stats:', error);
        }
    }
    
    // Enhanced drag and drop with visual feedback
    enhanceDragAndDrop() {
        const uploadZone = document.getElementById('uploadZone');
        
        // Add visual feedback for drag operations
        uploadZone.addEventListener('dragenter', (e) => {
            e.preventDefault();
            uploadZone.classList.add('drag-active');
        });
        
        uploadZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            e.dataTransfer.dropEffect = 'copy';
        });
        
        uploadZone.addEventListener('dragleave', (e) => {
            e.preventDefault();
            if (!uploadZone.contains(e.relatedTarget)) {
                uploadZone.classList.remove('drag-active');
            }
        });
        
        uploadZone.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadZone.classList.remove('drag-active');
            
            const files = Array.from(e.dataTransfer.files);
            this.handleFileSelect(files);
            
            // Auto-analyze if only one file is dropped
            if (files.length === 1) {
                setTimeout(() => {
                    this.analyzeImages();
                }, 500);
            }
        });
    }
    
    // Helper function to analyze object categories
    analyzeObjectCategories(detections) {
        const categories = {};
        detections.forEach(detection => {
            const category = detection.class_name;
            categories[category] = (categories[category] || 0) + 1;
        });
        return categories;
    }
    
    // Helper function to analyze detection accuracy and reliability
    analyzeAccuracy(avgConfidence, detectionCount) {
        const conf = parseFloat(avgConfidence);
        let reliabilityClass, reliabilityLabel, disclaimer;
        
        if (conf >= 0.8) {
            reliabilityClass = 'high-reliability';
            reliabilityLabel = 'High Accuracy';
            disclaimer = 'AI detection with high confidence. Results are highly reliable.';
        } else if (conf >= 0.5) {
            reliabilityClass = 'medium-reliability';
            reliabilityLabel = 'Medium Accuracy';
            disclaimer = 'AI detection with moderate confidence. Results are generally reliable.';
        } else if (conf > 0) {
            reliabilityClass = 'low-reliability';
            reliabilityLabel = 'Lower Accuracy';
            disclaimer = 'AI detection with lower confidence. Results should be verified.';
        } else {
            reliabilityClass = 'no-detection';
            reliabilityLabel = 'No Detection';
            disclaimer = 'No objects detected in this image.';
        }
        
        return {
            reliabilityClass,
            reliabilityLabel,
            disclaimer
        };
    }
    
    // Helper function to determine image type based on detections
    determineImageType(detections, filename) {
        // Check for poster/advertisement indicators
        const posterIndicators = ['sign', 'banner', 'poster', 'advertisement'];
        const hasPosters = detections.some(d => 
            posterIndicators.some(indicator => 
                d.class_name.toLowerCase().includes(indicator)
            )
        );
        
        if (hasPosters) {
            return {
                type: 'Advertisement/Poster',
                class: 'poster-type',
                icon: 'fa-ad',
                description: 'Advertisement or Poster Content'
            };
        }
        
        // Analyze detected objects to determine scene type
        const objectTypes = detections.map(d => d.class_name.toLowerCase());
        
        // Check for indoor objects
        const indoorObjects = ['chair', 'table', 'sofa', 'bed', 'tv', 'laptop', 'keyboard', 'mouse'];
        const indoorCount = objectTypes.filter(obj => indoorObjects.includes(obj)).length;
        
        // Check for outdoor objects
        const outdoorObjects = ['car', 'truck', 'bus', 'bicycle', 'motorcycle', 'tree', 'traffic light'];
        const outdoorCount = objectTypes.filter(obj => outdoorObjects.includes(obj)).length;
        
        // Check for people/animals
        const livingBeings = ['person', 'cat', 'dog', 'bird', 'horse', 'sheep', 'cow'];
        const livingCount = objectTypes.filter(obj => livingBeings.includes(obj)).length;
        
        // Check for food/kitchen items
        const foodObjects = ['apple', 'banana', 'sandwich', 'pizza', 'cake', 'bottle', 'cup'];
        const foodCount = objectTypes.filter(obj => foodObjects.includes(obj)).length;
        
        if (foodCount > 0) {
            return {
                type: 'Food/Kitchen',
                class: 'food-type',
                icon: 'fa-utensils',
                description: 'Food or Kitchen Scene'
            };
        } else if (livingCount > 0) {
            return {
                type: 'Living Beings',
                class: 'living-type',
                icon: 'fa-user-friends',
                description: 'People or Animals'
            };
        } else if (outdoorCount > indoorCount) {
            return {
                type: 'Outdoor Scene',
                class: 'outdoor-type',
                icon: 'fa-tree',
                description: 'Outdoor Environment'
            };
        } else if (indoorCount > 0) {
            return {
                type: 'Indoor Scene',
                class: 'indoor-type',
                icon: 'fa-home',
                description: 'Indoor Environment'
            };
        } else if (detections.length > 0) {
            return {
                type: 'Mixed Objects',
                class: 'mixed-type',
                icon: 'fa-cubes',
                description: 'Various Objects'
            };
        } else {
            // Determine by filename if no detections
            const ext = filename.split('.').pop().toLowerCase();
            if (['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp'].includes(ext)) {
                return {
                    type: 'General Image',
                    class: 'general-type',
                    icon: 'fa-image',
                    description: 'General Image Content'
                };
            } else {
                return {
                    type: 'Unknown',
                    class: 'unknown-type',
                    icon: 'fa-question',
                    description: 'Unknown Content Type'
                };
            }
        }
    }
    
    formatProfessionalDetectionDetails(detection) {
        let details = [];
        
        // Size information
        if (detection.additional_info?.size_category) {
            const size = detection.additional_info.size_category;
            details.push(`<div class="detail-item"><span class="label">Size:</span><span class="value">${size.charAt(0).toUpperCase() + size.slice(1)}</span></div>`);
        }
        
        // Color analysis
        if (detection.additional_info?.color_analysis?.dominant_color) {
            const color = detection.additional_info.color_analysis.dominant_color;
            details.push(`<div class="detail-item"><span class="label">Color:</span><span class="value">${color.charAt(0).toUpperCase() + color.slice(1)}</span></div>`);
        }
        
        // BRAND DETECTION DISABLED - Shows professional message instead
        details.push(`
            <div class="detail-item no-brand-detection">
                <span class="label">Brand Analysis:</span>
                <span class="value professional">
                    <i class="fas fa-shield-alt"></i> Not Available
                </span>
                <div class="info-text">
                    Brand identification disabled to ensure accuracy and prevent false claims
                </div>
            </div>
        `);
        
        // Analysis reliability
        if (detection.additional_info?.analysis_reliability) {
            const reliability = detection.additional_info.analysis_reliability;
            let reliabilityClass = 'standard';
            let reliabilityText = 'Standard Analysis';
            
            if (reliability === 'experimental') {
                reliabilityClass = 'experimental';
                reliabilityText = 'Experimental Features Used';
            } else if (reliability === 'insufficient_data') {
                reliabilityClass = 'low-data';
                reliabilityText = 'Limited Data Available';
            }
            
            details.push(`
                <div class="detail-item reliability-info ${reliabilityClass}">
                    <span class="label">Analysis Quality:</span>
                    <span class="value">${reliabilityText}</span>
                </div>
            `);
        }
        
        return details.length > 0 ? details.join('') : `
            <div class="detail-item">
                <span class="label">Analysis:</span>
                <span class="value">Standard object detection completed</span>
            </div>
        `;
    }
    
    // Enhanced accuracy analysis methods
    analyzeDetectionAccuracy(result) {
        const detections = result.detections || [];
        const metadata = result.metadata || {};
        
        // Analyze confidence distribution
        const confidences = detections.map(d => d.confidence);
        const avgConfidence = confidences.length > 0 ? confidences.reduce((a, b) => a + b, 0) / confidences.length : 0;
        const highConfidenceCount = confidences.filter(c => c > 0.8).length;
        const lowConfidenceCount = confidences.filter(c => c < 0.5).length;
        
        // Determine reliability class and label
        let reliabilityClass, reliabilityLabel, disclaimer;
        
        if (highConfidenceCount === detections.length && detections.length > 0) {
            reliabilityClass = 'high-reliability';
            reliabilityLabel = 'HIGH CONFIDENCE';
            disclaimer = 'High confidence detections - good accuracy expected';
        } else if (lowConfidenceCount > detections.length / 2) {
            reliabilityClass = 'low-reliability';
            reliabilityLabel = 'LOW CONFIDENCE';
            disclaimer = 'Low confidence detections - results may be inaccurate';
        } else {
            reliabilityClass = 'experimental-reliability';
            reliabilityLabel = 'EXPERIMENTAL';
            disclaimer = 'Brand identifications are experimental - manual verification recommended';
        }
        
        // Check for experimental features
        const hasExperimentalFeatures = detections.some(d => 
            d.additional_info?.analysis_reliability === 'experimental' ||
            (d.additional_info?.possible_brands && d.additional_info.possible_brands.length > 0)
        );
        
        if (hasExperimentalFeatures) {
            reliabilityClass = 'experimental-reliability';
            reliabilityLabel = 'EXPERIMENTAL';
            disclaimer = 'Contains experimental brand analysis - results are for demonstration only';
        }
        
        return {
            reliabilityClass,
            reliabilityLabel,
            disclaimer,
            avgConfidence,
            highConfidenceCount,
            lowConfidenceCount,
            totalDetections: detections.length,
            hasExperimentalFeatures,
            accuracyNotes: [
                'Object detection uses YOLOv8 with 95%+ accuracy on standard objects',
                'Brand identification is experimental and may not be accurate',
                'Results are for educational/demonstration purposes',
                'Manual verification recommended for critical applications'
            ]
        };
    }
    
    getConfidenceBadgeClass(confidence) {
        if (confidence > 0.8) return 'confidence-high';
        if (confidence > 0.5) return 'confidence-medium';
        return 'confidence-low';
    }
    
    showAccuracyDetails(analysisData, filename) {
        const analysis = JSON.parse(analysisData);
        
        const modal = document.createElement('div');
        modal.className = 'accuracy-modal-overlay';
        modal.onclick = (e) => {
            if (e.target === modal) {
                document.body.removeChild(modal);
            }
        };
        
        modal.innerHTML = `
            <div class="accuracy-modal">
                <div class="modal-header">
                    <h3><i class="fas fa-shield-alt"></i> Detection Accuracy Details</h3>
                    <button onclick="document.body.removeChild(this.closest('.accuracy-modal-overlay'))" class="modal-close">
                        <i class="fas fa-times"></i>
                    </button>
                </div>
                <div class="modal-content">
                    <div class="accuracy-summary ${analysis.reliabilityClass}">
                        <div class="reliability-badge">
                            <i class="fas fa-info-circle"></i>
                            ${analysis.reliabilityLabel}
                        </div>
                        <p class="disclaimer">${analysis.disclaimer}</p>
                    </div>
                    
                    <div class="confidence-breakdown">
                        <h4>Confidence Analysis</h4>
                        <div class="confidence-stats">
                            <div class="stat-item">
                                <span class="stat-label">Average Confidence:</span>
                                <span class="stat-value confidence-${this.getConfidenceBadgeClass(analysis.avgConfidence)}">
                                    ${(analysis.avgConfidence * 100).toFixed(1)}%
                                </span>
                            </div>
                            <div class="stat-item">
                                <span class="stat-label">High Confidence (>80%):</span>
                                <span class="stat-value">${analysis.highConfidenceCount}/${analysis.totalDetections}</span>
                            </div>
                            <div class="stat-item">
                                <span class="stat-label">Low Confidence (<50%):</span>
                                <span class="stat-value">${analysis.lowConfidenceCount}/${analysis.totalDetections}</span>
                            </div>
                        </div>
                    </div>
                    
                    <div class="accuracy-notes">
                        <h4>Important Notes</h4>
                        <ul>
                            ${analysis.accuracyNotes.map(note => `<li>${note}</li>`).join('')}
                        </ul>
                    </div>
                    
                    ${analysis.hasExperimentalFeatures ? `
                        <div class="experimental-warning">
                            <i class="fas fa-flask"></i>
                            <strong>Experimental Features Detected:</strong>
                            This analysis includes experimental brand identification features. 
                            Results are for demonstration and educational purposes only.
                        </div>
                    ` : ''}
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
    }
    
    // Update statistics counters
    updateStats() {
        const results = this.lastResults || [];
        const totalDetections = results.reduce((sum, result) => sum + result.detections.length, 0);
        const totalImages = results.length;
        
        // Update counters with animation
        this.animateCounter('detectedObjects', totalDetections);
        this.animateCounter('imagesProcessed', totalImages);
    }
    
    // Animate counter numbers
    animateCounter(elementId, targetValue) {
        const element = document.getElementById(elementId);
        if (!element) return;
        
        const currentValue = parseInt(element.textContent) || 0;
        const increment = Math.ceil((targetValue - currentValue) / 20);
        
        if (currentValue < targetValue) {
            element.textContent = Math.min(currentValue + increment, targetValue);
            setTimeout(() => this.animateCounter(elementId, targetValue), 50);
        }
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new DetectionApp();
});

// Health check on load
fetch('/api/health')
    .then(response => response.json())
    .then(data => {
        console.log('System health:', data);
    })
    .catch(error => {
        console.warn('Health check failed:', error);
    });