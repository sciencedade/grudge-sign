import React, { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { CardDesign, DeviceStatus, Lang, ServoTemper } from '../types/grudge';
import { EPD_HEIGHT, EPD_WIDTH, renderCardToCanvas } from '../protocol/bitmapCodec';

export type CameraPreset = 'iso' | 'front' | 'side' | 'rear';
export type MountMode = 'desk' | 'door';
export type HardwareVariant = 'radar' | 'battery';

interface Props {
  lang: Lang;
  status: DeviceStatus;
  activeCard: CardDesign;
  triggerDistanceCm: number;
  simApproachActive: boolean;
  cameraPreset: CameraPreset;
  mountMode: MountMode;
  hardwareVariant: HardwareVariant;
  xrayMode: boolean;
  explodedMode: boolean;
  onToggleFlip: () => void;
  onCycleState: () => void;
  onForgive: () => void;
}

const CAMERA_PRESETS: Record<CameraPreset, { pos: [number, number, number]; target: [number, number, number] }> = {
  iso: { pos: [9.8, 8.6, 15.8], target: [0.0, 3.6, 0.3] },
  front: { pos: [0.0, 4.5, 18.8], target: [0.0, 4.1, 0.5] },
  side: { pos: [-16.8, 5.2, 7.6], target: [-1.8, 3.4, 0.6] },
  rear: { pos: [-8.8, 7.0, -15.6], target: [0.0, 3.1, -0.5] },
};

function createBackplateTexture(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 256;
  const ctx = c.getContext('2d');
  if (ctx) {
    ctx.fillStyle = '#2A2C32';
    ctx.fillRect(0, 0, c.width, c.height);
    ctx.strokeStyle = 'rgba(255,255,255,0.08)';
    ctx.lineWidth = 4;
    ctx.strokeRect(18, 18, c.width - 36, c.height - 36);
    ctx.fillStyle = '#5B5F6B';
    ctx.fillRect(c.width / 2 - 44, 52, 88, 6);
    ctx.fillStyle = '#B8BCC6';
    ctx.font = '700 32px "JetBrains Mono", monospace';
    ctx.textAlign = 'center';
    ctx.fillText('GRUDGESIGN', c.width / 2, 134);
    ctx.fillStyle = '#FF4D2E';
    ctx.font = '700 16px "JetBrains Mono", monospace';
    ctx.fillText('V2 · POCKET-MONOLITH · 24GHz RADAR', c.width / 2, 174);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

export const GrudgeSign3DCanvas: React.FC<Props> = ({
  lang,
  status,
  activeCard,
  triggerDistanceCm,
  simApproachActive,
  cameraPreset,
  mountMode,
  hardwareVariant,
  xrayMode,
  explodedMode,
  onToggleFlip,
  onCycleState,
  onForgive,
}) => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const [webglFailed, setWebglFailed] = useState(false);

  // Latest reactive props inside animation loop without recreating WebGL scene
  const stateRef = useRef({
    plaqueOpen: status.plaqueOpen,
    effectiveState: status.effectiveState,
    lastTemper: status.lastTemper,
    present: status.present,
    distanceCm: status.distanceCm,
    triggerDistanceCm,
    simApproachActive,
    mountMode,
    hardwareVariant,
    xrayMode,
    explodedMode,
    hiddenCleanPulse: status.hiddenCleanPulse,
  });
  stateRef.current = {
    plaqueOpen: status.plaqueOpen,
    effectiveState: status.effectiveState,
    lastTemper: status.lastTemper,
    present: status.present,
    distanceCm: status.distanceCm,
    triggerDistanceCm,
    simApproachActive,
    mountMode,
    hardwareVariant,
    xrayMode,
    explodedMode,
    hiddenCleanPulse: status.hiddenCleanPulse,
  };

  const callbacksRef = useRef({ onToggleFlip, onCycleState, onForgive });
  callbacksRef.current = { onToggleFlip, onCycleState, onForgive };

  // Offscreen E-Ink CanvasTexture updated whenever card/grudge changes
  const epdCanvasRef = useRef<HTMLCanvasElement | null>(null);
  const epdTextureRef = useRef<THREE.CanvasTexture | null>(null);
  const epdFlashUntilRef = useRef<number>(0);

  // Camera transition target ref
  const cameraLerpRef = useRef<{
    active: boolean;
    pos: THREE.Vector3;
    target: THREE.Vector3;
  }>({
    active: false,
    pos: new THREE.Vector3(...CAMERA_PRESETS.iso.pos),
    target: new THREE.Vector3(...CAMERA_PRESETS.iso.target),
  });

  // Update E-Ink offscreen canvas texture whenever card design or grudge count updates
  useEffect(() => {
    if (!epdCanvasRef.current) {
      const c = document.createElement('canvas');
      c.width = EPD_WIDTH;
      c.height = EPD_HEIGHT;
      epdCanvasRef.current = c;
    }
    const canvas = epdCanvasRef.current;
    const commit = (img?: HTMLImageElement) => {
      renderCardToCanvas(canvas, activeCard, status.grudgeCount, {
        drawLiveBadge: true,
        customImage: img,
      });
      if (epdTextureRef.current) {
        epdTextureRef.current.needsUpdate = true;
      }
      epdFlashUntilRef.current = performance.now() + 140;
    };
    if (activeCard.customImageDataUrl) {
      const img = new Image();
      img.onload = () => commit(img);
      img.src = activeCard.customImageDataUrl;
    } else {
      commit();
    }
  }, [activeCard, status.grudgeCount]);

  // Brief dark-invert E-Ink anti-ghost flash pulse when hidden refresh finishes
  useEffect(() => {
    if (status.hiddenCleanPulse > 0) {
      epdFlashUntilRef.current = performance.now() + 260;
    }
  }, [status.hiddenCleanPulse]);

  // Animate camera smoothly when user clicks a preset button
  useEffect(() => {
    const preset = CAMERA_PRESETS[cameraPreset];
    cameraLerpRef.current = {
      active: true,
      pos: new THREE.Vector3(...preset.pos),
      target: new THREE.Vector3(...preset.target),
    };
  }, [cameraPreset]);

  useEffect(() => {
    const host = containerRef.current;
    if (!host) return;

    let renderer: THREE.WebGLRenderer;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: 'high-performance' });
    } catch {
      setWebglFailed(true);
      return;
    }

    const width = Math.max(host.clientWidth, 320);
    const height = Math.max(host.clientHeight, 320);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(width, height);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.08;
    host.innerHTML = '';
    host.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#1B1D22');
    scene.fog = new THREE.Fog('#1B1D22', 26, 56);

    const camera = new THREE.PerspectiveCamera(34, width / height, 0.1, 120);
    camera.position.set(...CAMERA_PRESETS.iso.pos);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.target.set(...CAMERA_PRESETS.iso.target);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.minDistance = 8.5;
    controls.maxDistance = 32;
    controls.maxPolarAngle = Math.PI * 0.56;
    controls.addEventListener('start', () => {
      cameraLerpRef.current.active = false;
    });

    // Studio 3-point lighting
    scene.add(new THREE.HemisphereLight('#FFFDF8', '#30343F', 0.95));

    const keyLight = new THREE.DirectionalLight('#FFF6EA', 1.85);
    keyLight.position.set(10, 16, 14);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.set(1024, 1024);
    keyLight.shadow.camera.near = 2;
    keyLight.shadow.camera.far = 42;
    keyLight.shadow.camera.left = -12;
    keyLight.shadow.camera.right = 12;
    keyLight.shadow.camera.top = 12;
    keyLight.shadow.camera.bottom = -8;
    keyLight.shadow.bias = -0.0005;
    scene.add(keyLight);

    const rimLight = new THREE.DirectionalLight('#93C5FD', 0.65);
    rimLight.position.set(-12, 9, -12);
    scene.add(rimLight);

    const warmFill = new THREE.PointLight('#FF6B4A', 0.38, 20);
    warmFill.position.set(-6, 3, 6);
    scene.add(warmFill);

    // Track disposables cleanly
    const geometries: THREE.BufferGeometry[] = [];
    const materials: THREE.Material[] = [];
    const regG = <T extends THREE.BufferGeometry>(g: T): T => {
      geometries.push(g);
      return g;
    };
    const regM = <T extends THREE.Material>(m: T): T => {
      materials.push(m);
      return m;
    };

    // Studio Desk Surface & Calibration Radar Grid
    const deskMat = regM(new THREE.MeshStandardMaterial({ color: '#24272E', roughness: 0.85, metalness: 0.08 }));
    const deskFloor = new THREE.Mesh(regG(new THREE.CylinderGeometry(24, 24, 0.4, 64)), deskMat);
    deskFloor.position.set(0, -0.2, 0);
    deskFloor.receiveShadow = true;
    scene.add(deskFloor);

    const gridHelper = new THREE.GridHelper(32, 32, 0x3f4452, 0x2c303a);
    gridHelper.position.y = 0.005;
    scene.add(gridHelper);

    // Architectural Door Slab (shown in DOOR mode behind Z=-1.0)
    const doorGroup = new THREE.Group();
    const doorSlab = new THREE.Mesh(
      regG(new THREE.BoxGeometry(19, 14, 0.8)),
      regM(new THREE.MeshStandardMaterial({ color: '#5A4638', roughness: 0.72, metalness: 0.05 }))
    );
    doorSlab.position.set(0, 5.2, -1.45);
    doorSlab.receiveShadow = true;
    doorGroup.add(doorSlab);
    scene.add(doorGroup);

    // Whole device root (supports SLAM micro-recoil)
    const deviceRoot = new THREE.Group();
    scene.add(deviceRoot);

    // ---------------------------------------------------------------------
    // 1. 01_Base_Housing V2 Pocket-Monolith (126 x 57 x 21.5 mm -> 1 unit=10mm)
    // ---------------------------------------------------------------------
    const housingMat = regM(
      new THREE.MeshStandardMaterial({
        color: '#E4E1DA',
        roughness: 0.52,
        metalness: 0.04,
      })
    );
    const xrayEdgeMat = regM(
      new THREE.LineBasicMaterial({ color: '#38BDF8', transparent: true, opacity: 0.55 })
    );
    const housingDarkCavityMat = regM(
      new THREE.MeshStandardMaterial({ color: '#1B1D22', roughness: 0.8, metalness: 0.08 })
    );
    const housingGroup = new THREE.Group();
    const housingShellMeshes: THREE.Mesh[] = [];
    const xrayEdgeGroup = new THREE.Group();
    housingGroup.add(xrayEdgeGroup);
    deviceRoot.add(housingGroup);

    const addShellBox = (
      parent: THREE.Group,
      x0: number,
      y0: number,
      z0: number,
      x1: number,
      y1: number,
      z1: number,
      mat: THREE.Material = housingMat
    ) => {
      const boxGeo = regG(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0));
      const mesh = new THREE.Mesh(boxGeo, mat);
      mesh.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      parent.add(mesh);
      if (mat === housingMat) {
        housingShellMeshes.push(mesh);
        const edge = new THREE.LineSegments(regG(new THREE.EdgesGeometry(boxGeo)), xrayEdgeMat);
        edge.position.copy(mesh.position);
        xrayEdgeGroup.add(edge);
      }
      return mesh;
    };

    // Center body outer shell (open cavity at back Z=0..1.95 so X-Ray shows electronics)
    addShellBox(housingGroup, -3.72, 0.0, 0.0, 5.74, 0.2, 2.15); // bottom
    addShellBox(housingGroup, -3.72, 3.64, 0.0, 5.74, 3.84, 2.15); // top
    addShellBox(housingGroup, -3.72, 0.2, 1.95, 6.02, 3.64, 2.15); // front face

    // Left Grip Column (servo + radar bay)
    addShellBox(housingGroup, -6.3, 0.0, 0.0, -3.72, 0.24, 2.15); // bottom
    addShellBox(housingGroup, -6.3, 5.48, 0.0, -3.72, 5.7, 2.15); // top
    addShellBox(housingGroup, -6.3, 1.98, 0.0, -3.72, 2.22, 2.15); // internal rib separating radar & servo
    addShellBox(housingGroup, -6.3, 0.24, 0.0, -6.1, 5.48, 2.15); // outer -X wall
    addShellBox(housingGroup, -6.1, 0.24, 2.02, -3.72, 2.0, 2.15); // 1.2mm front radar window
    addShellBox(housingGroup, -6.1, 2.22, 1.98, -3.72, 5.48, 2.15); // front servo cover
    addShellBox(housingGroup, -3.84, 2.22, 0.0, -3.72, 5.48, 2.15); // inner servo cheek

    // Front lower-left radar recessed bezel frame
    const bezelBorderMat = regM(new THREE.MeshStandardMaterial({ color: '#3B3D44', roughness: 0.6 }));
    addShellBox(housingGroup, -6.05, 0.3, 2.14, -3.87, 0.36, 2.18, bezelBorderMat);
    addShellBox(housingGroup, -6.05, 1.84, 2.14, -3.87, 1.9, 2.18, bezelBorderMat);
    addShellBox(housingGroup, -6.05, 0.36, 2.14, -5.99, 1.84, 2.18, bezelBorderMat);
    addShellBox(housingGroup, -3.93, 0.36, 2.14, -3.87, 1.84, 2.18, bezelBorderMat);

    // Right Minimal Hinge Ear (5.6mm wide)
    addShellBox(housingGroup, 5.74, 0.0, 0.0, 6.3, 0.2, 2.15);
    addShellBox(housingGroup, 5.74, 3.64, 0.0, 6.3, 4.9, 2.15);
    addShellBox(housingGroup, 6.02, 0.2, 0.0, 6.3, 3.64, 1.1);
    addShellBox(housingGroup, 6.02, 0.2, 1.9, 6.3, 3.64, 2.15);

    // Subtle Dark Inner Backing Liner inside main cavity (hidden in xray)
    const cavityTray = addShellBox(housingGroup, -3.52, 0.2, 1.85, 5.95, 3.64, 1.95, housingDarkCavityMat);
    cavityTray.castShadow = false;

    // ---------------------------------------------------------------------
    // 1B. Battery Edition Dual-Bay Shell (126 x 57 x 29.5 mm)
    // ---------------------------------------------------------------------
    const housingBatteryGroup = new THREE.Group();
    const batteryXrayEdges = new THREE.Group();
    housingBatteryGroup.add(batteryXrayEdges);
    deviceRoot.add(housingBatteryGroup);

    const addBattBox = (
      x0: number,
      y0: number,
      z0: number,
      x1: number,
      y1: number,
      z1: number,
      mat: THREE.Material = housingMat,
      edgeMat: THREE.Material = xrayEdgeMat
    ) => {
      const boxGeo = regG(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0));
      const mesh = new THREE.Mesh(boxGeo, mat);
      mesh.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      housingBatteryGroup.add(mesh);
      if (mat === housingMat) {
        housingShellMeshes.push(mesh);
        const edge = new THREE.LineSegments(regG(new THREE.EdgesGeometry(boxGeo)), edgeMat);
        edge.position.copy(mesh.position);
        batteryXrayEdges.add(edge);
      }
      return mesh;
    };

    // Center & Right Ear outer shell (Z in [0.0, 2.95])
    addBattBox(-3.72, 0.0, 0.0, 5.74, 0.2, 2.95);
    addBattBox(-3.72, 3.64, 0.0, 5.74, 3.84, 2.95);
    addBattBox(-3.72, 0.2, 2.73, 6.02, 3.64, 2.95);
    addBattBox(5.74, 0.0, 0.0, 6.3, 0.2, 2.95);
    addBattBox(5.74, 3.64, 0.0, 6.3, 4.9, 2.95);
    addBattBox(6.02, 0.2, 0.0, 6.3, 3.64, 2.2);
    addBattBox(6.02, 0.2, 2.8, 6.3, 3.64, 2.95);
    // Left Grip outer shell (Z in [0.0, 2.95])
    addBattBox(-6.3, 0.0, 0.0, -3.72, 0.24, 2.95);
    addBattBox(-6.3, 5.48, 0.0, -3.72, 5.7, 2.95);
    addBattBox(-6.3, 1.98, 0.0, -3.72, 2.22, 2.95);
    addBattBox(-6.3, 0.24, 0.85, -6.1, 4.35, 2.95);
    addBattBox(-6.1, 0.24, 2.73, -3.72, 2.0, 2.95);
    addBattBox(-6.1, 2.22, 2.79, -3.72, 5.48, 2.95);
    addBattBox(-3.84, 2.22, 0.0, -3.72, 5.48, 2.95);

    // Integral 1.5 mm Anti-Puncture Partition Wall (Z in [1.15, 1.30]) highlighted in emerald in X-Ray!
    const partMat = regM(
      new THREE.MeshStandardMaterial({
        color: '#10B981',
        transparent: true,
        opacity: 0.32,
        roughness: 0.4,
        depthWrite: false,
      })
    );
    const partWall = new THREE.Mesh(regG(new THREE.BoxGeometry(9.6, 3.44, 0.15)), partMat);
    partWall.position.set(1.1, 1.92, 1.225);
    housingBatteryGroup.add(partWall);

    const battCavityTray = addBattBox(-3.52, 0.2, 2.63, 5.95, 3.64, 2.73, housingDarkCavityMat);
    battCavityTray.castShadow = false;

    // Stainless M3x14 Right Hinge Bolt Head on Right Ear
    const steelMat = regM(new THREE.MeshStandardMaterial({ color: '#C8CDD6', roughness: 0.28, metalness: 0.88 }));
    const hingeBolt = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.27, 0.27, 0.32, 20)), steelMat);
    hingeBolt.rotation.z = Math.PI / 2;
    hingeBolt.position.set(6.16, 4.45, 1.35);
    deviceRoot.add(hingeBolt);

    // Interactive Dual Side Tactile Buttons (-X wall at X=-6.3, clickable via Raycaster!)
    const btnStateMat = regM(new THREE.MeshStandardMaterial({ color: '#2F3239', roughness: 0.4 }));
    const btnActionMat = regM(new THREE.MeshStandardMaterial({ color: '#FF4D2E', roughness: 0.38 }));
    const btnStateMesh = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.18, 0.18, 0.36, 18)), btnStateMat);
    btnStateMesh.rotation.z = Math.PI / 2;
    btnStateMesh.position.set(-6.34, 0.75, 0.85);
    btnStateMesh.userData = { action: 'cycle_state' };
    deviceRoot.add(btnStateMesh);

    const btnActionMesh = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.18, 0.18, 0.36, 18)), btnActionMat);
    btnActionMesh.rotation.z = Math.PI / 2;
    btnActionMesh.position.set(-6.34, 1.6, 0.85);
    btnActionMesh.userData = { action: 'forgive' };
    deviceRoot.add(btnActionMesh);

    // Radar Active Micro LED on front chin corner
    const radarLedMat = regM(
      new THREE.MeshStandardMaterial({
        color: '#22C55E',
        emissive: '#22C55E',
        emissiveIntensity: 0.2,
        roughness: 0.3,
      })
    );
    const radarLed = new THREE.Mesh(regG(new THREE.SphereGeometry(0.065, 12, 12)), radarLedMat);
    radarLed.position.set(-4.08, 1.72, 2.16);
    deviceRoot.add(radarLed);

    // ---------------------------------------------------------------------
    // 2. Internal Real-Size Multi-Body Electronics Group
    // ---------------------------------------------------------------------
    const electronicsGroup = new THREE.Group();
    deviceRoot.add(electronicsGroup);

    const pcbBlack = regM(new THREE.MeshStandardMaterial({ color: '#1F2126', roughness: 0.65 }));
    const pcbBlue = regM(new THREE.MeshStandardMaterial({ color: '#1B4388', roughness: 0.52 }));
    const pcbGreen = regM(new THREE.MeshStandardMaterial({ color: '#1D7440', roughness: 0.55 }));
    const copperMat = regM(new THREE.MeshStandardMaterial({ color: '#E0AE42', roughness: 0.28, metalness: 0.85 }));
    const rfCanMat = regM(new THREE.MeshStandardMaterial({ color: '#D0D5DC', roughness: 0.26, metalness: 0.86 }));
    const servoBlue = regM(new THREE.MeshStandardMaterial({ color: '#21417A', roughness: 0.45 }));

    // ESP32-S3-DevKitC-1 (6.9 x 2.54 cm at (2.55, 2.0, 1.25))
    addShellBox(electronicsGroup, -0.9, 0.73, 1.25, 6.0, 3.27, 1.41, pcbBlack);
    addShellBox(electronicsGroup, -0.2, 1.15, 1.41, 1.6, 2.85, 1.72, rfCanMat); // WROOM RF shield
    addShellBox(electronicsGroup, 5.23, 0.95, 1.41, 6.0, 1.85, 1.73, rfCanMat); // USB-C 1
    addShellBox(electronicsGroup, 5.23, 2.15, 1.41, 6.0, 3.05, 1.73, rfCanMat); // USB-C 2
    addShellBox(electronicsGroup, -0.1, 0.78, 0.55, 5.4, 0.94, 1.25, copperMat); // Bottom pin row 1
    addShellBox(electronicsGroup, -0.1, 3.06, 0.55, 5.4, 3.22, 1.25, copperMat); // Bottom pin row 2

    // HLK-LD2410C Radar (2.2 x 1.6 cm at (-4.96, 1.1, 1.88)) + 4 copper patch antennas
    addShellBox(electronicsGroup, -6.06, 0.3, 1.76, -3.86, 1.9, 1.88, pcbBlue);
    for (const px of [-5.58, -5.17, -4.75, -4.34]) {
      addShellBox(electronicsGroup, px - 0.14, 0.6, 1.88, px + 0.14, 1.6, 1.92, copperMat);
    }

    // MG90S Servo (-3.8, 4.45, 1.35) + gear turret + metallic brass spline
    addShellBox(electronicsGroup, -6.05, 2.75, 0.74, -3.8, 5.03, 1.96, servoBlue);
    addShellBox(electronicsGroup, -4.55, 2.265, 0.74, -4.3, 5.515, 1.96, servoBlue);
    const servoTurret = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.59, 0.59, 0.18, 24)), servoBlue);
    servoTurret.rotation.z = Math.PI / 2;
    servoTurret.position.set(-3.75, 4.45, 1.35);
    electronicsGroup.add(servoTurret);
    const servoSpline = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.245, 0.245, 0.42, 20)), copperMat);
    servoSpline.rotation.z = Math.PI / 2;
    servoSpline.position.set(-3.5, 4.45, 1.35);
    electronicsGroup.add(servoSpline);

    // 1000uF Electrolytic Cap + AO3400 MOSFET + 12mm Piezo Buzzer
    const capBody = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.5, 0.5, 1.65, 20)), servoBlue);
    capBody.rotation.z = Math.PI / 2;
    capBody.position.set(-2.32, 0.95, 1.0);
    electronicsGroup.add(capBody);
    addShellBox(electronicsGroup, -3.0, 1.95, 1.35, -1.2, 3.35, 1.51, pcbGreen);
    const buzzer = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.6, 0.6, 0.95, 22)), pcbBlack);
    buzzer.rotation.x = Math.PI / 2;
    buzzer.position.set(-2.1, 2.65, 0.52);
    electronicsGroup.add(buzzer);

    // ---------------------------------------------------------------------
    // 2B. Battery Edition Internal Multi-Body Electronics (AM312 + 103450 LiPo + TP4056 + SX1308 + Magnets)
    // ---------------------------------------------------------------------
    const batteryElectronicsGroup = new THREE.Group();
    deviceRoot.add(batteryElectronicsGroup);

    const pouchMat = regM(new THREE.MeshStandardMaterial({ color: '#D2D8E2', roughness: 0.28, metalness: 0.85 }));
    const kaptonMat = regM(new THREE.MeshStandardMaterial({ color: '#D98622', roughness: 0.35, metalness: 0.25 }));
    const domeMat = regM(new THREE.MeshStandardMaterial({ color: '#F7F7F5', roughness: 0.32 }));

    // Front Logic Bay (Z in [1.30, 2.73])
    addShellBox(batteryElectronicsGroup, -0.9, 0.73, 2.2, 6.0, 3.27, 2.36, pcbBlack);
    addShellBox(batteryElectronicsGroup, -0.2, 1.15, 2.36, 1.6, 2.85, 2.66, rfCanMat);
    addShellBox(batteryElectronicsGroup, 5.23, 0.95, 2.36, 6.0, 1.85, 2.68, rfCanMat);
    addShellBox(batteryElectronicsGroup, 5.23, 2.15, 2.36, 6.0, 3.05, 2.68, rfCanMat);
    addShellBox(batteryElectronicsGroup, -0.1, 0.78, 1.45, 5.4, 0.94, 2.2, copperMat);
    addShellBox(batteryElectronicsGroup, -0.1, 3.06, 1.45, 5.4, 3.22, 2.2, copperMat);

    // AM312 PIR Sensor (-4.96, 1.1, 2.1) with protruding white Fresnel Dome
    addShellBox(batteryElectronicsGroup, -5.58, 0.48, 2.1, -4.34, 1.72, 2.22, pcbGreen);
    const pirNeck = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.47, 0.47, 0.32, 24)), rfCanMat);
    pirNeck.rotation.x = Math.PI / 2;
    pirNeck.position.set(-4.96, 1.1, 2.38);
    batteryElectronicsGroup.add(pirNeck);
    const pirDome = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.5, 0.5, 0.55, 24)), domeMat);
    pirDome.rotation.x = Math.PI / 2;
    pirDome.position.set(-4.96, 1.1, 2.8);
    batteryElectronicsGroup.add(pirDome);
    const pirCap = new THREE.Mesh(regG(new THREE.SphereGeometry(0.48, 20, 14, 0, Math.PI * 2, 0, Math.PI / 2)), domeMat);
    pirCap.rotation.x = Math.PI / 2;
    pirCap.position.set(-4.96, 1.1, 3.05);
    batteryElectronicsGroup.add(pirCap);

    // MG90S Servo (Z=2.15)
    addShellBox(batteryElectronicsGroup, -6.05, 2.75, 1.54, -3.8, 5.03, 2.76, servoBlue);
    addShellBox(batteryElectronicsGroup, -4.55, 2.265, 1.54, -4.3, 5.515, 2.76, servoBlue);
    const bTurret = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.59, 0.59, 0.18, 24)), servoBlue);
    bTurret.rotation.z = Math.PI / 2;
    bTurret.position.set(-3.75, 4.45, 2.15);
    batteryElectronicsGroup.add(bTurret);
    const bSpline = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.245, 0.245, 0.42, 20)), copperMat);
    bSpline.rotation.z = Math.PI / 2;
    bSpline.position.set(-3.5, 4.45, 2.15);
    batteryElectronicsGroup.add(bSpline);

    // Cap + MOSFET front bay
    const bCap = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.5, 0.5, 1.65, 20)), servoBlue);
    bCap.rotation.z = Math.PI / 2;
    bCap.position.set(-2.32, 0.95, 2.05);
    batteryElectronicsGroup.add(bCap);
    addShellBox(batteryElectronicsGroup, -3.0, 1.95, 2.15, -1.2, 3.35, 2.31, pcbGreen);

    // Rear Power Bay (Z in [0.0, 1.15]): 103450 LiPo + Kapton BMS + TP4056 + SX1308 + SS12D00 + Buzzer
    addShellBox(batteryElectronicsGroup, 0.0, 0.22, 0.1, 4.9, 3.62, 1.06, pouchMat);
    addShellBox(batteryElectronicsGroup, -0.1, 0.3, 0.2, 0.0, 3.54, 0.9, kaptonMat);
    addShellBox(batteryElectronicsGroup, -6.05, 1.9, 0.3, -3.45, 3.6, 0.42, pcbBlue); // TP4056 PCB
    addShellBox(batteryElectronicsGroup, -6.32, 2.3, 0.42, -5.3, 3.2, 0.74, rfCanMat); // TP4056 USB-C port
    addShellBox(batteryElectronicsGroup, -3.1, 0.25, 0.2, -0.3, 1.95, 0.32, pcbGreen); // SX1308 PCB
    addShellBox(batteryElectronicsGroup, -2.6, 0.6, 0.32, -1.6, 1.6, 0.8, housingDarkCavityMat); // SX1308 inductor
    addShellBox(batteryElectronicsGroup, -6.05, 4.27, 0.46, -5.61, 5.13, 0.84, rfCanMat); // SS12D00 body
    addShellBox(batteryElectronicsGroup, -6.45, 4.54, 0.51, -6.05, 4.86, 0.79, pcbBlack); // SS12D00 slide knob
    const bBuzzer = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.6, 0.6, 0.95, 22)), pcbBlack);
    bBuzzer.rotation.x = Math.PI / 2;
    bBuzzer.position.set(-1.7, 2.85, 0.52);
    batteryElectronicsGroup.add(bBuzzer);

    // 4x N35 Hidden Magnetic Door-Slam Latch Discs (2 in housing skin Z=2.73..2.88 + 2 in plaque)
    for (const mx of [-1.39, 3.41]) {
      const mDisc = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.25, 0.25, 0.15, 20)), rfCanMat);
      mDisc.rotation.x = Math.PI / 2;
      mDisc.position.set(mx, 1.05, 2.8);
      batteryElectronicsGroup.add(mDisc);
    }

    // ---------------------------------------------------------------------
    // 3. 03_Flip_Plaque Wing (Hinged at (PLAQUE_X=1.01, HINGE_Y=4.45, HINGE_Z=1.35))
    // ---------------------------------------------------------------------
    const plaquePivot = new THREE.Group();
    plaquePivot.position.set(1.01, 4.45, 1.35);
    deviceRoot.add(plaquePivot);

    const plaqueMat = regM(new THREE.MeshStandardMaterial({ color: '#2B2D34', roughness: 0.44, metalness: 0.1 }));
    const plaquePlate = new THREE.Mesh(regG(new THREE.BoxGeometry(9.36, 4.16, 0.62)), plaqueMat);
    plaquePlate.position.set(0.0, -2.08, 1.21); // Z in [0.90, 1.52]
    plaquePlate.castShadow = true;
    plaquePlate.receiveShadow = true;
    plaquePlate.userData = { action: 'toggle_flip' };
    plaquePivot.add(plaquePlate);

    // Twin Hinge Knuckles + Necks + White Nylon Servo Horn
    for (const kx of [-3.98, 3.98]) {
      const knuckle = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.42, 0.42, 1.4, 24)), plaqueMat);
      knuckle.rotation.z = Math.PI / 2;
      knuckle.position.set(kx, 0.0, 0.0);
      knuckle.castShadow = true;
      knuckle.userData = { action: 'toggle_flip' };
      plaquePivot.add(knuckle);

      const neck = new THREE.Mesh(regG(new THREE.BoxGeometry(1.4, 0.4, 1.15)), plaqueMat);
      neck.position.set(kx, -0.2, 0.575);
      neck.castShadow = true;
      plaquePivot.add(neck);
    }

    const hornMat = regM(new THREE.MeshStandardMaterial({ color: '#F2F0EA', roughness: 0.45 }));
    const horn = new THREE.Mesh(regG(new THREE.BoxGeometry(0.18, 0.36, 0.84)), hornMat);
    horn.position.set(-4.21, -0.18, 0.42);
    plaquePivot.add(horn);

    // Dark Glass Border + 4x Stainless M2.5 Screws on -Z (front display side when open)
    const glassMat = regM(new THREE.MeshStandardMaterial({ color: '#14161A', roughness: 0.18, metalness: 0.15 }));
    const glassPanel = new THREE.Mesh(regG(new THREE.BoxGeometry(7.9, 3.67, 0.08)), glassMat);
    glassPanel.position.set(0.0, -2.08, 0.90);
    glassPanel.userData = { action: 'toggle_flip' };
    plaquePivot.add(glassPanel);

    for (const sx of [-4.225, 4.225]) {
      for (const sy of [-3.73, -0.43]) {
        const screw = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.18, 0.18, 0.06, 14)), steelMat);
        screw.rotation.x = Math.PI / 2;
        screw.position.set(sx, sy, 0.89);
        plaquePivot.add(screw);
      }
    }

    // Live E-Ink Display CanvasTexture (rotation.x = PI -> upright & +Z facing when opened -180 deg)
    if (!epdCanvasRef.current) {
      const c = document.createElement('canvas');
      c.width = EPD_WIDTH;
      c.height = EPD_HEIGHT;
      renderCardToCanvas(c, activeCard, status.grudgeCount, { drawLiveBadge: true });
      epdCanvasRef.current = c;
    }
    const epdTex = new THREE.CanvasTexture(epdCanvasRef.current);
    epdTex.colorSpace = THREE.SRGBColorSpace;
    epdTex.magFilter = THREE.NearestFilter;
    epdTex.minFilter = THREE.LinearFilter;
    epdTextureRef.current = epdTex;

    const epdScreenMat = regM(
      new THREE.MeshStandardMaterial({
        map: epdTex,
        color: '#FFFFFF',
        roughness: 0.88,
        metalness: 0.0,
      })
    );
    const epdScreen = new THREE.Mesh(regG(new THREE.PlaneGeometry(6.69, 2.905)), epdScreenMat);
    epdScreen.rotation.x = Math.PI;
    epdScreen.position.set(0.0, -2.08, 0.855);
    epdScreen.userData = { action: 'toggle_flip' };
    plaquePivot.add(epdScreen);

    // Matte Closed Backplate Face (+Z_local = 1.525, faces visitor when 0 deg closed)
    const backTex = createBackplateTexture();
    const backPlateMat = regM(new THREE.MeshStandardMaterial({ map: backTex, roughness: 0.5 }));
    const backPlateFace = new THREE.Mesh(regG(new THREE.PlaneGeometry(8.9, 3.8)), backPlateMat);
    backPlateFace.position.set(0.0, -2.08, 1.525);
    backPlateFace.userData = { action: 'toggle_flip' };
    plaquePivot.add(backPlateFace);

    // ---------------------------------------------------------------------
    // 4. Explodable Rear Cover + 4x M3 Bolts + Switchable Desk / Door Mount
    // ---------------------------------------------------------------------
    const rearCoverGroup = new THREE.Group();
    deviceRoot.add(rearCoverGroup);

    const coverMat = regM(new THREE.MeshStandardMaterial({ color: '#303238', roughness: 0.56 }));
    addShellBox(rearCoverGroup, -3.72, 0.0, -0.25, 6.3, 3.84, 0.0, coverMat);
    addShellBox(rearCoverGroup, -6.3, 0.0, -0.25, -3.72, 5.7, 0.0, coverMat);
    addShellBox(rearCoverGroup, -1.8, 0.7, -0.65, 1.8, 3.3, -0.25, coverMat); // Dovetail rail

    const boltsGroup = new THREE.Group();
    deviceRoot.add(boltsGroup);
    for (const [bx, by] of [
      [-4.15, 0.55],
      [-3.35, 3.44],
      [5.45, 0.37],
      [5.45, 3.5],
    ]) {
      const m3 = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.24, 0.24, 0.3, 14)), steelMat);
      m3.rotation.x = Math.PI / 2;
      m3.position.set(bx, by, -0.35);
      boltsGroup.add(m3);
    }

    const mountGroup = new THREE.Group();
    deviceRoot.add(mountGroup);

    // Compact 64x42mm Graphite Desk Stand
    const deskStandSub = new THREE.Group();
    const standMat = regM(new THREE.MeshStandardMaterial({ color: '#2F3138', roughness: 0.52 }));
    addShellBox(deskStandSub, -3.2, 0.0, -4.45, 3.2, 0.45, -0.25, standMat);
    addShellBox(deskStandSub, -2.2, 0.45, -1.0, 2.2, 3.6, -0.25, standMat);
    addShellBox(deskStandSub, -1.95, 0.45, -3.2, -1.55, 2.2, -1.0, standMat);
    addShellBox(deskStandSub, 1.55, 0.45, -3.2, 1.95, 2.2, -1.0, standMat);
    mountGroup.add(deskStandSub);

    // Compact 60x37.5mm Terracotta Door Hook Plate
    const doorHookSub = new THREE.Group();
    const terracottaMat = regM(new THREE.MeshStandardMaterial({ color: '#E8542A', roughness: 0.45 }));
    addShellBox(doorHookSub, -3.0, 0.3, -1.0, 3.0, 3.75, -0.25, terracottaMat);
    mountGroup.add(doorHookSub);

    // ---------------------------------------------------------------------
    // 5. 24GHz mmWave Radar Volumetric Cones + Visitor Approach Marker
    // ---------------------------------------------------------------------
    const radarGroup = new THREE.Group();
    radarGroup.position.set(-4.96, 1.1, 2.2);
    scene.add(radarGroup);

    const radarRings: { mesh: THREE.Mesh; mat: THREE.MeshBasicMaterial; phase: number }[] = [];
    for (let i = 0; i < 3; i++) {
      const rMat = regM(
        new THREE.MeshBasicMaterial({
          color: '#FF4D2E',
          transparent: true,
          opacity: 0.0,
          side: THREE.DoubleSide,
          depthWrite: false,
        })
      );
      const ring = new THREE.Mesh(regG(new THREE.RingGeometry(0.65, 0.78, 36, 1, -0.75, 1.5)), rMat);
      ring.rotation.x = -Math.PI / 2;
      radarGroup.add(ring);
      radarRings.push({ mesh: ring, mat: rMat, phase: i / 3 });
    }

    // Distance Floor Rail + Moving Visitor Target Beacon along +Z
    const railMesh = new THREE.Mesh(
      regG(new THREE.BoxGeometry(0.08, 0.02, 11.0)),
      regM(new THREE.MeshBasicMaterial({ color: '#3F4452' }))
    );
    railMesh.position.set(-4.96, 0.02, 7.8);
    scene.add(railMesh);

    const visitorGroup = new THREE.Group();
    const visitorMat = regM(
      new THREE.MeshStandardMaterial({
        color: '#FF4D2E',
        emissive: '#FF4D2E',
        emissiveIntensity: 0.6,
        roughness: 0.3,
      })
    );
    const visitorPuck = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.52, 0.62, 0.25, 24)), visitorMat);
    visitorPuck.position.y = 0.14;
    const visitorStem = new THREE.Mesh(regG(new THREE.CylinderGeometry(0.14, 0.14, 1.5, 16)), visitorMat);
    visitorStem.position.y = 0.95;
    const visitorHead = new THREE.Mesh(regG(new THREE.SphereGeometry(0.32, 18, 18)), visitorMat);
    visitorHead.position.y = 1.85;
    visitorGroup.add(visitorPuck, visitorStem, visitorHead);
    scene.add(visitorGroup);

    // ---------------------------------------------------------------------
    // 6. Raycaster Click Interaction (Click plaque to flip, side buttons to act!)
    // ---------------------------------------------------------------------
    const raycaster = new THREE.Raycaster();
    const pointer = new THREE.Vector2();
    let downX = 0;
    let downY = 0;
    let buttonDepressUntil = 0;
    let depressedWhich: 'cycle_state' | 'forgive' | null = null;

    const onPointerDown = (e: PointerEvent) => {
      downX = e.clientX;
      downY = e.clientY;
    };
    const onPointerUp = (e: PointerEvent) => {
      if (Math.hypot(e.clientX - downX, e.clientY - downY) > 6) return; // drag orbit, not click
      const rect = renderer.domElement.getBoundingClientRect();
      pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(pointer, camera);
      const hits = raycaster.intersectObjects([plaquePivot, btnStateMesh, btnActionMesh], true);
      if (hits.length === 0) return;
      const act = hits[0].object.userData?.action as string | undefined;
      if (act === 'toggle_flip') {
        callbacksRef.current.onToggleFlip();
      } else if (act === 'cycle_state') {
        buttonDepressUntil = performance.now() + 180;
        depressedWhich = 'cycle_state';
        callbacksRef.current.onCycleState();
      } else if (act === 'forgive') {
        buttonDepressUntil = performance.now() + 180;
        depressedWhich = 'forgive';
        callbacksRef.current.onForgive();
      }
    };
    const onPointerMove = (e: PointerEvent) => {
      const rect = renderer.domElement.getBoundingClientRect();
      pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(pointer, camera);
      const hits = raycaster.intersectObjects([plaquePivot, btnStateMesh, btnActionMesh], true);
      renderer.domElement.style.cursor = hits.length > 0 ? 'pointer' : 'grab';
    };

    renderer.domElement.addEventListener('pointerdown', onPointerDown);
    renderer.domElement.addEventListener('pointerup', onPointerUp);
    renderer.domElement.addEventListener('pointermove', onPointerMove);

    // ResizeObserver for crisp responsive viewport
    const ro = new ResizeObserver((entries) => {
      for (const entry of entries) {
        const w = Math.max(entry.contentRect.width, 300);
        const h = Math.max(entry.contentRect.height, 280);
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        renderer.setSize(w, h);
      }
    });
    ro.observe(host);

    // ---------------------------------------------------------------------
    // 7. Real-Time Physics / Servo Temper / X-Ray / Exploded Loop
    // ---------------------------------------------------------------------
    let currentDeg = stateRef.current.plaqueOpen ? 180 : 0;
    let velDeg = 0;
    let currentExplode = 0;
    let lastTime = performance.now();
    let rafId = 0;

    const temperStiffness: Record<ServoTemper, [number, number]> = {
      GENTLE: [38, 12],
      BRISK: [130, 17],
      SLAM: [260, 10], // low damping -> snappy 191° overshoot bounce!
      JITTER: [210, 14],
      PEEK: [48, 13],
      FLOP_DEAD: [26, 9],
    };

    const animate = (now: number) => {
      const dt = Math.min((now - lastTime) / 1000, 0.05);
      lastTime = now;
      const st = stateRef.current;

      // 0) Hardware Edition Swap (USB Radar V2 vs Wireless Battery V2)
      const isBatt = st.hardwareVariant === 'battery';
      housingGroup.visible = !isBatt;
      electronicsGroup.visible = !isBatt;
      housingBatteryGroup.visible = isBatt;
      batteryElectronicsGroup.visible = isBatt;
      partWall.visible = isBatt && st.xrayMode;

      const hingeZ = isBatt ? 2.15 : 1.35;
      plaquePivot.position.z = hingeZ;
      hingeBolt.position.z = hingeZ;
      btnStateMesh.position.z = isBatt ? 1.65 : 0.85;
      btnActionMesh.position.z = isBatt ? 1.65 : 0.85;
      radarGroup.position.z = isBatt ? 3.08 : 2.2;

      // 1) Camera smooth preset transition
      if (cameraLerpRef.current.active) {
        camera.position.lerp(cameraLerpRef.current.pos, 0.12);
        controls.target.lerp(cameraLerpRef.current.target, 0.12);
        if (camera.position.distanceTo(cameraLerpRef.current.pos) < 0.05) {
          cameraLerpRef.current.active = false;
        }
      }
      controls.update();

      // 2) Spring-damper MG90S Servo Physics (0..180 deg, rotated negative X in Three.js)
      let targetDeg = st.plaqueOpen ? (st.effectiveState === 'DEAD' ? 160 : 180) : 0;
      if (st.plaqueOpen && st.lastTemper === 'JITTER') {
        targetDeg += Math.sin(now * 0.048) * 6.5;
      }
      const [stiff, damp] = temperStiffness[st.lastTemper] ?? [110, 15];
      const accel = (targetDeg - currentDeg) * stiff - velDeg * damp;
      velDeg += accel * dt;
      currentDeg = Math.max(-6, Math.min(194, currentDeg + velDeg * dt));
      plaquePivot.rotation.x = -(currentDeg * Math.PI) / 180;

      // Micro chassis recoil when SLAM hits top stop
      if (st.lastTemper === 'SLAM' && st.plaqueOpen && currentDeg > 176 && Math.abs(velDeg) > 45) {
        deviceRoot.rotation.x = Math.sin(now * 0.04) * 0.018;
      } else {
        deviceRoot.rotation.x *= 0.84;
      }

      // 3) Side tactile button physical depression
      const dep = now < buttonDepressUntil;
      btnStateMesh.position.x = dep && depressedWhich === 'cycle_state' ? -6.22 : -6.34;
      btnActionMesh.position.x = dep && depressedWhich === 'forgive' ? -6.22 : -6.34;

      // 4) X-Ray Housing Transparency, Blueprint Edges & Cavity Toggle
      const targetOpacity = st.xrayMode ? 0.14 : 1.0;
      housingMat.transparent = st.xrayMode || housingMat.opacity < 0.99;
      housingMat.opacity += (targetOpacity - housingMat.opacity) * 0.18;
      housingMat.depthWrite = !st.xrayMode && housingMat.opacity > 0.95;
      for (const sm of housingShellMeshes) {
        sm.renderOrder = st.xrayMode ? 2 : 0;
        sm.castShadow = !st.xrayMode;
      }
      xrayEdgeGroup.visible = st.xrayMode;
      batteryXrayEdges.visible = st.xrayMode;
      cavityTray.visible = !st.xrayMode;
      battCavityTray.visible = !st.xrayMode;

      // 5) Exploded View Smooth Slide (keep door slab safely behind exploded mount!)
      const targetExp = st.explodedMode ? 1.0 : 0.0;
      currentExplode += (targetExp - currentExplode) * 0.14;
      rearCoverGroup.position.z = -currentExplode * 2.4;
      boltsGroup.position.z = -currentExplode * 3.8;
      mountGroup.position.z = -currentExplode * 5.2;
      doorSlab.position.z = -1.45 - currentExplode * 5.2;

      // 6) Desk vs Door Mount Visibility & Placement
      const isDoor = st.mountMode === 'door';
      deskStandSub.visible = !isDoor;
      doorHookSub.visible = isDoor;
      doorGroup.visible = isDoor;
      deskFloor.visible = !isDoor;
      gridHelper.visible = !isDoor;
      railMesh.visible = !isDoor;
      deviceRoot.position.y = isDoor ? 2.2 : 0.0;

      // 7) 24GHz mmWave Radar Pulses & Scaled Visitor Beacon
      const inRange = st.simApproachActive && st.distanceCm <= st.triggerDistanceCm;
      radarLedMat.emissiveIntensity = inRange ? 1.6 : st.simApproachActive ? 0.8 : 0.15;
      radarLedMat.color.set(inRange ? '#FF4D2E' : '#22C55E');
      radarLedMat.emissive.set(inRange ? '#FF4D2E' : '#22C55E');

      for (const ring of radarRings) {
        const t = ((now * 0.00055 + ring.phase) % 1.0);
        const s = 0.4 + t * 4.4;
        ring.mesh.scale.set(s, s, 1);
        ring.mesh.position.z = t * 2.2;
        ring.mat.color.set(inRange ? '#FF4D2E' : '#38BDF8');
        ring.mat.opacity = (1 - t) * (st.simApproachActive ? 0.72 : 0.24);
      }

      visitorGroup.visible = st.simApproachActive && !isDoor;
      const mappedZ = 2.6 + ((st.distanceCm - 15) / 225) * 9.8;
      visitorGroup.position.set(-4.96, 0.0, mappedZ);
      visitorMat.color.set(inRange ? '#FF4D2E' : '#38BDF8');
      visitorMat.emissive.set(inRange ? '#FF4D2E' : '#38BDF8');

      // 8) E-Ink brief black/white refresh flash
      epdScreenMat.color.set(now < epdFlashUntilRef.current ? '#9CA3AF' : '#FFFFFF');

      renderer.render(scene, camera);
      rafId = requestAnimationFrame(animate);
    };

    rafId = requestAnimationFrame(animate);

    return () => {
      cancelAnimationFrame(rafId);
      ro.disconnect();
      renderer.domElement.removeEventListener('pointerdown', onPointerDown);
      renderer.domElement.removeEventListener('pointerup', onPointerUp);
      renderer.domElement.removeEventListener('pointermove', onPointerMove);
      controls.dispose();
      epdTex.dispose();
      backTex.dispose();
      geometries.forEach((g) => g.dispose());
      materials.forEach((m) => m.dispose());
      renderer.dispose();
    };
    // Intentionally mounted once; all reactive state updates stream via refs
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  if (webglFailed) {
    return (
      <div className="flex h-full min-h-[420px] flex-col items-center justify-center rounded-xl bg-[#181A1F] p-6 text-center text-zinc-300">
        <p className="font-mono text-xs text-[#FF4D2E]">WEBGL UNAVAILABLE · FALLBACK VIEW</p>
        <p className="mt-2 text-sm font-bold">{activeCard.title}</p>
        <p className="mt-1 font-mono text-xs text-zinc-400">
          {lang === 'zh' ? '当前环境不支持 WebGL，点击上方按钮仍可控制真机/状态' : 'WebGL unavailable in current browser context.'}
        </p>
      </div>
    );
  }

  return <div ref={containerRef} className="h-full w-full select-none" />;
};
