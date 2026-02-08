import React, { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';

interface LiquidEtherProps {
  className?: string;
  amplitude?: number;
  frequency?: number;
  speed?: number;
  colors?: string[];
  noiseIntensity?: number;
  interactive?: boolean;
  flowDirection?: 'horizontal' | 'vertical' | 'radial';
  particleCount?: number;
}

const LiquidEther: React.FC<LiquidEtherProps> = ({
  className = '',
  amplitude = 0.5,
  frequency = 0.3,
  speed = 0.5,
  colors = ['#00ffff', '#ff00ff', '#ffff00'],
  noiseIntensity = 0.8,
  interactive = true,
  flowDirection = 'radial',
  particleCount = 1000
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const sceneRef = useRef<THREE.Scene>();
  const rendererRef = useRef<THREE.WebGLRenderer>();
  const materialRef = useRef<THREE.ShaderMaterial>();
  const mouseRef = useRef({ x: 0, y: 0 });
  const timeRef = useRef(0);
  const frameRef = useRef<number>();
  const [isLoaded, setIsLoaded] = useState(false);

  // Vertex Shader for fluid distortion
  const vertexShader = `
    varying vec2 vUv;
    varying vec3 vPosition;
    uniform float uTime;
    uniform float uAmplitude;
    uniform float uFrequency;
    uniform vec2 uMouse;
    uniform float uNoiseIntensity;
    
    // Simplex noise function
    vec3 mod289(vec3 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
    vec2 mod289(vec2 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
    vec3 permute(vec3 x) { return mod289(((x*34.0)+1.0)*x); }

    float snoise(vec2 v) {
      const vec4 C = vec4(0.211324865405187, 0.366025403784439, -0.577350269189626, 0.024390243902439);
      vec2 i = floor(v + dot(v, C.yy));
      vec2 x0 = v - i + dot(i, C.xx);
      vec2 i1 = (x0.x > x0.y) ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
      vec4 x12 = x0.xyxy + C.xxzz;
      x12.xy -= i1;
      i = mod289(i);
      vec3 p = permute(permute(i.y + vec3(0.0, i1.y, 1.0)) + i.x + vec3(0.0, i1.x, 1.0));
      vec3 m = max(0.5 - vec3(dot(x0,x0), dot(x12.xy,x12.xy), dot(x12.zw,x12.zw)), 0.0);
      m = m*m;
      m = m*m;
      vec3 x = 2.0 * fract(p * C.www) - 1.0;
      vec3 h = abs(x) - 0.5;
      vec3 ox = floor(x + 0.5);
      vec3 a0 = x - ox;
      m *= 1.79284291400159 - 0.85373472095314 * (a0*a0 + h*h);
      vec3 g;
      g.x = a0.x * x0.x + h.x * x0.y;
      g.yz = a0.yz * x12.xz + h.yz * x12.yw;
      return 130.0 * dot(m, g);
    }
    
    void main() {
      vUv = uv;
      vec3 pos = position;
      
      // Interactive mouse influence
      float mouseInfluence = 1.0 - length(uv - uMouse) * 2.0;
      mouseInfluence = smoothstep(0.0, 1.0, mouseInfluence);
      
      // Layered noise for complex fluid motion
      float noise1 = snoise(uv * uFrequency + uTime * 0.2) * uAmplitude;
      float noise2 = snoise(uv * uFrequency * 2.0 + uTime * 0.3) * uAmplitude * 0.5;
      float noise3 = snoise(uv * uFrequency * 4.0 + uTime * 0.5) * uAmplitude * 0.25;
      
      float totalNoise = (noise1 + noise2 + noise3) * uNoiseIntensity;
      totalNoise += mouseInfluence * 0.3;
      
      // Apply different flow directions
      if (${flowDirection === 'horizontal' ? 'true' : 'false'}) {
        pos.x += totalNoise;
        pos.y += sin(uv.x * 10.0 + uTime) * 0.1;
      } else if (${flowDirection === 'vertical' ? 'true' : 'false'}) {
        pos.y += totalNoise;
        pos.x += sin(uv.y * 10.0 + uTime) * 0.1;
      } else {
        // Radial flow
        vec2 center = vec2(0.5, 0.5);
        vec2 dir = normalize(uv - center);
        pos.xy += dir * totalNoise * 0.5;
      }
      
      vPosition = pos;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
    }
  `;

  // Fragment Shader for ethereal colors
  const fragmentShader = `
    varying vec2 vUv;
    varying vec3 vPosition;
    uniform float uTime;
    uniform vec3 uColor1;
    uniform vec3 uColor2;
    uniform vec3 uColor3;
    uniform vec2 uMouse;
    uniform float uSpeed;
    
    float hash(vec2 p) {
      return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
    }
    
    float noise(vec2 p) {
      vec2 i = floor(p);
      vec2 f = fract(p);
      vec2 u = f * f * (3.0 - 2.0 * f);
      return mix(
        mix(hash(i + vec2(0.0, 0.0)), hash(i + vec2(1.0, 0.0)), u.x),
        mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x),
        u.y
      );
    }
    
    void main() {
      vec2 uv = vUv;
      float time = uTime * uSpeed;
      
      // Create flowing patterns
      float pattern1 = noise(uv * 3.0 + time * 0.5);
      float pattern2 = noise(uv * 6.0 - time * 0.3);
      float pattern3 = noise(uv * 12.0 + time * 0.7);
      
      // Combine patterns
      float combined = pattern1 * 0.5 + pattern2 * 0.3 + pattern3 * 0.2;
      
      // Mouse interaction
      float mouseDistance = length(uv - uMouse);
      float mouseEffect = 1.0 - smoothstep(0.0, 0.5, mouseDistance);
      combined += mouseEffect * 0.3;
      
      // Color mixing based on patterns
      vec3 color1 = uColor1;
      vec3 color2 = uColor2;
      vec3 color3 = uColor3;
      
      vec3 finalColor = mix(color1, color2, sin(combined * 3.14159 + time) * 0.5 + 0.5);
      finalColor = mix(finalColor, color3, cos(combined * 2.0 + time * 0.5) * 0.5 + 0.5);
      
      // Add ethereal glow
      float glow = 1.0 - length(uv - vec2(0.5));
      glow = pow(glow, 2.0);
      finalColor += glow * 0.2;
      
      // Add transparency for blending
      float alpha = 0.6 + sin(combined * 2.0 + time) * 0.2;
      alpha *= (1.0 - mouseDistance * 0.5);
      
      gl_FragColor = vec4(finalColor, alpha);
    }
  `;

  useEffect(() => {
    if (!containerRef.current) return;

    const container = containerRef.current;
    const { clientWidth: width, clientHeight: height } = container;

    // Scene setup
    const scene = new THREE.Scene();
    const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    
    const renderer = new THREE.WebGLRenderer({
      alpha: true,
      antialias: true,
      powerPreference: 'high-performance'
    });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    container.appendChild(renderer.domElement);

    // Convert color strings to THREE.Color objects
    const threeColors = colors.map(color => new THREE.Color(color));

    // Shader material
    const material = new THREE.ShaderMaterial({
      vertexShader,
      fragmentShader,
      uniforms: {
        uTime: { value: 0 },
        uAmplitude: { value: amplitude },
        uFrequency: { value: frequency },
        uSpeed: { value: speed },
        uNoiseIntensity: { value: noiseIntensity },
        uMouse: { value: new THREE.Vector2(0.5, 0.5) },
        uColor1: { value: threeColors[0] || new THREE.Color('#00ffff') },
        uColor2: { value: threeColors[1] || new THREE.Color('#ff00ff') },
        uColor3: { value: threeColors[2] || new THREE.Color('#ffff00') }
      },
      transparent: true,
      blending: THREE.AdditiveBlending
    });

    // Geometry (full screen plane)
    const geometry = new THREE.PlaneGeometry(2, 2, 128, 128);
    const mesh = new THREE.Mesh(geometry, material);
    scene.add(mesh);

    // Particle system for additional effects
    const particleGeometry = new THREE.BufferGeometry();
    const positions = new Float32Array(particleCount * 3);
    const colors = new Float32Array(particleCount * 3);
    
    for (let i = 0; i < particleCount; i++) {
      positions[i * 3] = (Math.random() - 0.5) * 4;
      positions[i * 3 + 1] = (Math.random() - 0.5) * 4;
      positions[i * 3 + 2] = (Math.random() - 0.5) * 2;
      
      const color = threeColors[Math.floor(Math.random() * threeColors.length)];
      colors[i * 3] = color.r;
      colors[i * 3 + 1] = color.g;
      colors[i * 3 + 2] = color.b;
    }
    
    particleGeometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    particleGeometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    
    const particleMaterial = new THREE.PointsMaterial({
      size: 0.02,
      transparent: true,
      opacity: 0.6,
      vertexColors: true,
      blending: THREE.AdditiveBlending
    });
    
    const particles = new THREE.Points(particleGeometry, particleMaterial);
    scene.add(particles);

    // Store references
    sceneRef.current = scene;
    rendererRef.current = renderer;
    materialRef.current = material;

    // Mouse interaction
    const handleMouseMove = (event: MouseEvent) => {
      if (!interactive) return;
      
      const rect = container.getBoundingClientRect();
      mouseRef.current.x = (event.clientX - rect.left) / rect.width;
      mouseRef.current.y = 1.0 - (event.clientY - rect.top) / rect.height;
    };

    if (interactive) {
      container.addEventListener('mousemove', handleMouseMove);
    }

    // Resize handler
    const handleResize = () => {
      const { clientWidth: newWidth, clientHeight: newHeight } = container;
      renderer.setSize(newWidth, newHeight);
      camera.updateProjectionMatrix();
    };

    window.addEventListener('resize', handleResize);

    // Animation loop
    const animate = () => {
      timeRef.current += 0.016;
      
      if (material && material.uniforms) {
        material.uniforms.uTime.value = timeRef.current;
        material.uniforms.uMouse.value.set(mouseRef.current.x, mouseRef.current.y);
      }
      
      // Animate particles
      if (particles) {
        particles.rotation.y += 0.001;
        const positions = particles.geometry.attributes.position.array as Float32Array;
        for (let i = 0; i < particleCount; i++) {
          positions[i * 3 + 1] += Math.sin(timeRef.current + i * 0.1) * 0.001;
        }
        particles.geometry.attributes.position.needsUpdate = true;
      }
      
      renderer.render(scene, camera);
      frameRef.current = requestAnimationFrame(animate);
    };

    animate();
    setIsLoaded(true);

    // Cleanup
    return () => {
      if (frameRef.current) {
        cancelAnimationFrame(frameRef.current);
      }
      if (interactive) {
        container.removeEventListener('mousemove', handleMouseMove);
      }
      window.removeEventListener('resize', handleResize);
      
      // Dispose of Three.js resources
      geometry.dispose();
      material.dispose();
      particleGeometry.dispose();
      particleMaterial.dispose();
      renderer.dispose();
      
      if (container.contains(renderer.domElement)) {
        container.removeChild(renderer.domElement);
      }
    };
  }, [amplitude, frequency, speed, colors, noiseIntensity, interactive, flowDirection, particleCount]);

  return (
    <div
      ref={containerRef}
      className={`absolute inset-0 overflow-hidden pointer-events-none ${className}`}
      style={{
        opacity: isLoaded ? 1 : 0,
        transition: 'opacity 1s ease-in-out'
      }}
    />
  );
};

export default LiquidEther;