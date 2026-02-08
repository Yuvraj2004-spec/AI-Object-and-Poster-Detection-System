/**
 * ULTRA SIMPLE DETECTION APP - NO COMPLEXITY, JUST WORKS
 */

class SimpleDetectionApp {
    constructor() {
        this.apiBase = '';
        this.init();
    }

    init() {
        console.log('🚀 Initializing Simple Detection App');
        
        // Setup navigation FIRST
        this.setupNavigation();
        
        // Setup drag and drop - MATCH ACTUAL HTML IDs
        const dropZone = document.getElementById('uploadZone');
        if (dropZone) {
            dropZone.addEventListener('dragover', (e) => {
                e.preventDefault();
                dropZone.classList.add('drag-over');
            });
            
            dropZone.addEventListener('dragleave', () => {
                dropZone.classList.remove('drag-over');
            });
            
            dropZone.addEventListener('drop', (e) => {
                e.preventDefault();
                dropZone.classList.remove('drag-over');
                const files = Array.from(e.dataTransfer.files);
                this.processFiles(files);
            });
            
            dropZone.addEventListener('click', () => {
                document.getElementById('fileInput').click();
            });
        }
        
        // Setup file input - MATCH ACTUAL HTML ID
        const imageInput = document.getElementById('fileInput');
        if (imageInput) {
            imageInput.addEventListener('change', (e) => {
                const files = Array.from(e.target.files);
                this.processFiles(files);
            });
        }
        
        // Setup camera
        const startCameraBtn = document.getElementById('startCamera');
        const stopCameraBtn = document.getElementById('stopCamera');
        const captureBtn = document.getElementById('captureImage');
        
        if (startCameraBtn) {
            startCameraBtn.addEventListener('click', () => this.startCamera());
        }
        if (stopCameraBtn) {
            stopCameraBtn.addEventListener('click', () => this.stopCamera());
        }
        if (captureBtn) {
            captureBtn.addEventListener('click', () => this.captureImage());
        }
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
                
                console.log('📑 Switched to section:', targetId);
            });
        });
        
        console.log('✅ Navigation setup complete');
    }

    async processFiles(files) {
        if (!files || files.length === 0) {
            alert('No files selected');
            return;
        }

        console.log(`📁 Processing ${files.length} file(s)`);
        this.showLoading(true);
        
        const resultsContainer = document.getElementById('resultsContainer');
        if (resultsContainer) {
            resultsContainer.innerHTML = '<div class="loading-message"><i class="fas fa-spinner fa-spin"></i> Analyzing...</div>';
        }

        for (const file of files) {
            try {
                console.log(`🔍 Analyzing: ${file.name}`);
                const result = await this.analyzeImage(file);
                console.log('✅ Result received:', result);
                this.displayResult(result, file.name);
            } catch (error) {
                console.error('❌ Error:', error);
                this.showError(`Failed to analyze ${file.name}: ${error.message}`);
            }
        }
        
        this.showLoading(false);
    }

    async analyzeImage(file) {
        const formData = new FormData();
        formData.append('image', file);
        formData.append('detection_type', 'objects');
        formData.append('confidence_threshold', '0.25');
        formData.append('return_annotated_image', 'true');

        const response = await fetch(`${this.apiBase}/api/detect/upload-and-analyze`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error(`Server error: ${response.status}`);
        }

        return await response.json();
    }

    displayResult(result, filename) {
        console.log('📊 Displaying result for:', filename);
        
        const resultsContainer = document.getElementById('resultsContainer');
        if (!resultsContainer) {
            console.error('Results container not found!');
            return;
        }

        // Clear loading message
        if (resultsContainer.innerHTML.includes('loading-message')) {
            resultsContainer.innerHTML = '';
        }

        // Create result card with dark theme styling
        const card = document.createElement('div');
        card.className = 'result-card';
        card.style.cssText = `
            background: linear-gradient(145deg, #21262D 0%, #30363D 100%);
            border: 2px solid rgba(0, 255, 171, 0.3);
            padding: 25px;
            margin: 15px 0;
            border-radius: 16px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.6);
        `;

        const detections = result.detections || [];
        const count = detections.length;

        let html = `
            <h3 style="color: #EAEAEA; margin: 0 0 20px 0; font-family: 'Inter', sans-serif; display: flex; align-items: center; gap: 10px;">
                <i class="fas fa-image" style="color: #00FFAB;"></i> 
                <span style="color: #EAEAEA;">${filename}</span>
            </h3>
            <div style="background: linear-gradient(135deg, rgba(0, 255, 171, 0.2) 0%, rgba(0, 217, 255, 0.2) 100%); 
                        padding: 20px; 
                        border-radius: 12px; 
                        margin-bottom: 20px;
                        border: 1px solid rgba(0, 255, 171, 0.3);">
                <strong style="font-size: 32px; color: #00FFAB; font-family: 'Inter', sans-serif;">
                    ${count} ${count === 1 ? 'Object' : 'Objects'} Detected!
                </strong>
            </div>
        `;

        if (result.annotated_image_url) {
            html += `
                <div style="margin: 20px 0; border-radius: 12px; overflow: hidden; border: 2px solid #30363D;">
                    <img src="${result.annotated_image_url}" 
                         alt="Detection Result" 
                         style="width: 100%; height: auto; display: block;">
                </div>
            `;
        }

        if (count > 0) {
            html += '<div style="margin-top: 25px;"><h4 style="color: #00FFAB; font-family: Inter; margin-bottom: 15px; font-size: 20px;"><i class="fas fa-list"></i> Detailed Detection Results:</h4>';
            
            detections.forEach((det, i) => {
                const confidence = (det.confidence * 100).toFixed(1);
                const confidenceColor = confidence > 80 ? '#00FFAB' : confidence > 50 ? '#FFD700' : '#FF4C29';
                
                // Extract detailed info
                const additionalInfo = det.additional_info || {};
                const colorAnalysis = additionalInfo.color_analysis || {};
                const brands = additionalInfo.possible_brands || [];
                const characteristics = additionalInfo.characteristics || [];
                const details = additionalInfo.details || [];
                const shapeAnalysis = additionalInfo.shape_analysis || {};
                
                html += `
                    <div style="background: rgba(48, 54, 61, 0.5); 
                                padding: 20px; 
                                margin: 15px 0; 
                                border-radius: 12px; 
                                border-left: 4px solid ${confidenceColor};
                                border: 1px solid rgba(0, 255, 171, 0.2);">
                        
                        <!-- Object Header -->
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px;">
                            <strong style="font-size: 22px; color: #EAEAEA; font-family: 'Inter', sans-serif;">
                                <i class="fas fa-tag" style="color: #00FFAB;"></i> ${det.class_name}
                            </strong>
                            <span style="background: ${confidenceColor}; 
                                        color: #0D1117; 
                                        padding: 8px 16px; 
                                        border-radius: 20px; 
                                        font-weight: bold;
                                        font-size: 16px;">
                                ${confidence}% Confident
                            </span>
                        </div>

                        <!-- Detailed Information Sections -->
                        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-top: 20px;">
                            
                            ${colorAnalysis.dominant_color ? `
                            <!-- Color Information -->
                            <div style="background: rgba(0, 255, 171, 0.05); padding: 15px; border-radius: 8px; border: 1px solid rgba(0, 255, 171, 0.2);">
                                <h5 style="color: #00FFAB; margin: 0 0 10px 0; font-size: 16px;">
                                    <i class="fas fa-palette"></i> Color Analysis
                                </h5>
                                <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
                                    <div style="width: 40px; 
                                                height: 40px; 
                                                border-radius: 8px; 
                                                background: rgb(${colorAnalysis.rgb_values ? colorAnalysis.rgb_values.join(',') : '128,128,128'});
                                                border: 2px solid #30363D;"></div>
                                    <div>
                                        <p style="color: #EAEAEA; margin: 0; font-size: 14px;">
                                            <strong>Dominant:</strong> ${colorAnalysis.dominant_color}
                                        </p>
                                        <p style="color: #8B949E; margin: 0; font-size: 12px;">
                                            Brightness: ${colorAnalysis.brightness ? Math.round(colorAnalysis.brightness) : 'N/A'}/255
                                        </p>
                                    </div>
                                </div>
                            </div>
                            ` : ''}

                            ${shapeAnalysis.aspect_ratio ? `
                            <!-- Shape Analysis -->
                            <div style="background: rgba(0, 217, 255, 0.05); padding: 15px; border-radius: 8px; border: 1px solid rgba(0, 217, 255, 0.2);">
                                <h5 style="color: #00D9FF; margin: 0 0 10px 0; font-size: 16px;">
                                    <i class="fas fa-shapes"></i> Shape Analysis
                                </h5>
                                <p style="color: #EAEAEA; margin: 5px 0; font-size: 13px;">
                                    <strong>Aspect Ratio:</strong> ${shapeAnalysis.aspect_ratio.toFixed(2)}
                                </p>
                                <p style="color: #EAEAEA; margin: 5px 0; font-size: 13px;">
                                    <strong>Compactness:</strong> ${(shapeAnalysis.compactness * 100).toFixed(0)}%
                                </p>
                                <p style="color: #EAEAEA; margin: 5px 0; font-size: 13px;">
                                    <strong>Shape Match:</strong> <span style="color: #00FFAB;">${shapeAnalysis.shape_match}</span>
                                </p>
                            </div>
                            ` : ''}
                        </div>

                        ${brands.length > 0 ? `
                        <!-- Brand Recognition -->
                        <div style="background: rgba(255, 215, 0, 0.05); 
                                    padding: 15px; 
                                    margin-top: 15px; 
                                    border-radius: 8px; 
                                    border: 1px solid rgba(255, 215, 0, 0.2);">
                            <h5 style="color: #FFD700; margin: 0 0 10px 0; font-size: 16px;">
                                <i class="fas fa-award"></i> Possible Brands/Logos
                            </h5>
                            <div style="display: flex; flex-wrap: wrap; gap: 8px;">
                                ${brands.map(brand => `
                                    <span style="background: rgba(255, 215, 0, 0.2); 
                                                color: #FFD700; 
                                                padding: 6px 12px; 
                                                border-radius: 16px; 
                                                font-size: 13px;
                                                border: 1px solid rgba(255, 215, 0, 0.3);">
                                        ${brand.toUpperCase()}
                                    </span>
                                `).join('')}
                            </div>
                        </div>
                        ` : ''}

                        ${characteristics.length > 0 ? `
                        <!-- Characteristics -->
                        <div style="background: rgba(139, 92, 246, 0.05); 
                                    padding: 15px; 
                                    margin-top: 15px; 
                                    border-radius: 8px; 
                                    border: 1px solid rgba(139, 92, 246, 0.2);">
                            <h5 style="color: #8B5CF6; margin: 0 0 10px 0; font-size: 16px;">
                                <i class="fas fa-info-circle"></i> Characteristics
                            </h5>
                            <div style="display: flex; flex-wrap: wrap; gap: 8px;">
                                ${characteristics.map(char => `
                                    <span style="background: rgba(139, 92, 246, 0.2); 
                                                color: #8B5CF6; 
                                                padding: 6px 12px; 
                                                border-radius: 16px; 
                                                font-size: 13px;
                                                border: 1px solid rgba(139, 92, 246, 0.3);">
                                        ${char}
                                    </span>
                                `).join('')}
                            </div>
                        </div>
                        ` : ''}

                        ${details.length > 0 ? `
                        <!-- Detailed Analysis -->
                        <div style="background: rgba(0, 255, 171, 0.03); 
                                    padding: 15px; 
                                    margin-top: 15px; 
                                    border-radius: 8px; 
                                    border: 1px solid rgba(0, 255, 171, 0.2);">
                            <h5 style="color: #00FFAB; margin: 0 0 10px 0; font-size: 16px;">
                                <i class="fas fa-microscope"></i> Complete Analysis
                            </h5>
                            <ul style="list-style: none; padding: 0; margin: 0;">
                                ${details.map(detail => `
                                    <li style="color: #EAEAEA; 
                                              padding: 8px 0; 
                                              font-size: 13px;
                                              border-bottom: 1px solid rgba(48, 54, 61, 0.5);">
                                        <i class="fas fa-chevron-right" style="color: #00FFAB; margin-right: 8px; font-size: 10px;"></i>
                                        ${detail}
                                    </li>
                                `).join('')}
                            </ul>
                        </div>
                        ` : ''}

                        <!-- Material & Size Info -->
                        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-top: 15px;">
                            ${additionalInfo.size_category ? `
                            <div style="background: rgba(255, 76, 41, 0.05); padding: 12px; border-radius: 8px; border: 1px solid rgba(255, 76, 41, 0.2);">
                                <p style="color: #FF4C29; margin: 0; font-size: 13px;">
                                    <i class="fas fa-ruler"></i> <strong>Size:</strong> ${additionalInfo.size_category}
                                </p>
                            </div>
                            ` : ''}
                            
                            ${additionalInfo.confidence_level ? `
                            <div style="background: rgba(0, 255, 171, 0.05); padding: 12px; border-radius: 8px; border: 1px solid rgba(0, 255, 171, 0.2);">
                                <p style="color: #00FFAB; margin: 0; font-size: 13px;">
                                    <i class="fas fa-check-circle"></i> <strong>Reliability:</strong> ${additionalInfo.confidence_level}
                                </p>
                            </div>
                            ` : ''}
                        </div>
                    </div>
                `;
            });
            
            html += '</div>';
        } else {
            html += '<p style="color: #8B949E; font-style: italic; text-align: center; padding: 20px;">No objects detected in this image.</p>';
        }

        card.innerHTML = html;
        resultsContainer.appendChild(card);

        // Switch to results tab
        const resultsTab = document.querySelector('[href="#results"]');
        if (resultsTab) {
            resultsTab.click();
        }
    }

    showError(message) {
        const resultsContainer = document.getElementById('resultsContainer');
        if (resultsContainer) {
            const errorDiv = document.createElement('div');
            errorDiv.style.cssText = 'background: #ffebee; border: 2px solid #f44336; padding: 15px; margin: 10px 0; border-radius: 5px; color: #c62828;';
            errorDiv.innerHTML = `<i class="fas fa-exclamation-triangle"></i> ${message}`;
            resultsContainer.appendChild(errorDiv);
        }
    }

    showLoading(show) {
        const overlay = document.getElementById('loadingOverlay');
        if (overlay) {
            overlay.style.display = show ? 'flex' : 'none';
        }
    }

    async startCamera() {
        try {
            const video = document.getElementById('cameraVideo');
            const canvas = document.getElementById('detectionCanvas');
            const stream = await navigator.mediaDevices.getUserMedia({ 
                video: { width: 1280, height: 720 } 
            });
            video.srcObject = stream;
            
            // Start real-time detection
            this.isDetecting = true;
            this.startRealTimeDetection();
            
            document.getElementById('startCamera').disabled = true;
            document.getElementById('stopCamera').disabled = false;
            document.getElementById('captureImage').disabled = false;
            
            console.log('📷 Camera started with real-time detection');
        } catch (error) {
            alert('Could not access camera: ' + error.message);
        }
    }

    stopCamera() {
        const video = document.getElementById('cameraVideo');
        if (video.srcObject) {
            video.srcObject.getTracks().forEach(track => track.stop());
            video.srcObject = null;
        }
        
        // Stop real-time detection
        this.isDetecting = false;
        
        // Clear canvas
        const canvas = document.getElementById('detectionCanvas');
        if (canvas) {
            const ctx = canvas.getContext('2d');
            ctx.clearRect(0, 0, canvas.width, canvas.height);
        }
        
        document.getElementById('startCamera').disabled = false;
        document.getElementById('stopCamera').disabled = true;
        document.getElementById('captureImage').disabled = true;
        
        console.log('📷 Camera stopped');
    }

    async startRealTimeDetection() {
        const video = document.getElementById('cameraVideo');
        const canvas = document.getElementById('detectionCanvas');
        
        if (!canvas) return;
        
        const ctx = canvas.getContext('2d');
        
        const detectFrame = async () => {
            if (!this.isDetecting || !video.videoWidth) {
                if (this.isDetecting) {
                    requestAnimationFrame(detectFrame);
                }
                return;
            }
            
            // Set canvas size to match video
            canvas.width = video.videoWidth;
            canvas.height = video.videoHeight;
            
            try {
                // Capture frame as blob
                const tempCanvas = document.createElement('canvas');
                tempCanvas.width = video.videoWidth;
                tempCanvas.height = video.videoHeight;
                const tempCtx = tempCanvas.getContext('2d');
                tempCtx.drawImage(video, 0, 0);
                
                const blob = await new Promise(resolve => tempCanvas.toBlob(resolve, 'image/jpeg', 0.8));
                const file = new File([blob], 'frame.jpg', { type: 'image/jpeg' });
                
                // Analyze frame
                const result = await this.analyzeImage(file);
                
                // Draw detections on canvas
                this.drawDetections(ctx, result.detections, canvas.width, canvas.height);
                
                // Show live details
                this.showLiveDetails(result.detections);
                
            } catch (error) {
                console.error('Detection error:', error);
            }
            
            // Continue detection (2 FPS for performance)
            setTimeout(() => {
                if (this.isDetecting) {
                    requestAnimationFrame(detectFrame);
                }
            }, 500);
        };
        
        detectFrame();
    }

    drawDetections(ctx, detections, width, height) {
        ctx.clearRect(0, 0, width, height);
        
        if (!detections || detections.length === 0) return;
        
        detections.forEach((det, i) => {
            const bbox = det.bbox;
            const color = `hsl(${(i * 137.5) % 360}, 70%, 50%)`;
            
            // Draw bounding box
            ctx.strokeStyle = color;
            ctx.lineWidth = 3;
            ctx.strokeRect(bbox.x1, bbox.y1, bbox.x2 - bbox.x1, bbox.y2 - bbox.y1);
            
            // Draw label background
            const label = `${det.class_name} ${(det.confidence * 100).toFixed(0)}%`;
            ctx.font = 'bold 16px Inter, sans-serif';
            const textWidth = ctx.measureText(label).width;
            
            ctx.fillStyle = color;
            ctx.fillRect(bbox.x1, bbox.y1 - 25, textWidth + 10, 25);
            
            // Draw label text
            ctx.fillStyle = '#FFFFFF';
            ctx.fillText(label, bbox.x1 + 5, bbox.y1 - 7);
        });
    }

    showLiveDetails(detections) {
        const liveInfo = document.getElementById('liveDetectionInfo');
        if (!liveInfo) return;
        
        if (!detections || detections.length === 0) {
            liveInfo.innerHTML = '<p style="color: #8B949E;">No objects detected in frame</p>';
            return;
        }
        
        let html = `<div style="color: #00FFAB; font-weight: bold; margin-bottom: 10px;">🎯 ${detections.length} Object(s) Detected</div>`;
        
        detections.forEach((det, i) => {
            const confidence = (det.confidence * 100).toFixed(1);
            html += `
                <div style="background: rgba(0, 255, 171, 0.1); padding: 8px; margin: 5px 0; border-radius: 5px; border-left: 3px solid #00FFAB;">
                    <strong style="color: #EAEAEA;">${det.class_name}</strong>
                    <span style="float: right; color: #00FFAB;">${confidence}%</span>
                </div>
            `;
        });
        
        liveInfo.innerHTML = html;
    }

    async captureImage() {
        const video = document.getElementById('cameraVideo');
        const canvas = document.createElement('canvas');
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        
        const ctx = canvas.getContext('2d');
        ctx.drawImage(video, 0, 0);
        
        canvas.toBlob(async (blob) => {
            const file = new File([blob], 'camera_capture.jpg', { type: 'image/jpeg' });
            await this.processFiles([file]);
        }, 'image/jpeg', 0.9);
    }
}

// Initialize app when page loads
document.addEventListener('DOMContentLoaded', () => {
    console.log('✅ DOM loaded, starting app...');
    window.detectionApp = new SimpleDetectionApp();
});
