import React from 'react';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {CanvasTexture, RepeatWrapping, SRGBColorSpace} from 'three';

function weathered(w: number, h: number, depth: number) {
  const mesh = new RoundedBoxGeometry(w, h, depth, 5, .105);
  const positions = mesh.attributes.position;
  for (let i = 0; i < positions.count; i++) {
    const x = positions.getX(i), y = positions.getY(i), z = positions.getZ(i);
    const ripple = .023 * Math.sin(x * 16 + y * 9 + z) + .014 * Math.sin(y * 27 - x * 19);
    positions.setXYZ(i, x + ripple, y + ripple * .64, z + ripple * .68);
  }
  mesh.computeVertexNormals();
  return mesh;
}
const letter = weathered(2.18, 1.57, .37);
const cover = weathered(2.42, 1.8, .27);

function claySurface() {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 192;
  const ctx = canvas.getContext('2d');
  if (ctx === null) throw new Error('Canvas surface is unavailable');
  const data = ctx.createImageData(192, 192);
  let seed = 1443;
  for (let p = 0; p < data.data.length; p += 4) {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    const variation = (seed / 2 ** 32 - .5) * 44;
    data.data[p] = 151 + variation;
    data.data[p+1] = 108 + variation;
    data.data[p+2] = 75 + variation;
    data.data[p+3] = 255;
  }
  ctx.putImageData(data,0,0);
  const texture = new CanvasTexture(canvas);
  texture.wrapS = texture.wrapT = RepeatWrapping;
  texture.repeat.set(2,2);
  texture.colorSpace = SRGBColorSpace;
  return texture;
}

const Camera: React.FC<{phase: number}> = ({phase}) => {
  const {camera} = useThree();
  const angle = .47 - phase * .33;
  camera.position.set(Math.sin(angle) * 5.2, 1.32 + phase * .33, Math.cos(angle) * 5.2);
  camera.lookAt(0, .19, 0);
  camera.updateMatrixWorld();
  return null;
};

export const ArchiveEnvelope: React.FC = () => {
  const {width, height, durationInFrames} = useVideoConfig();
  const surface = React.useMemo(claySurface, []);
  const phase = Math.min(1, useCurrentFrame() / Math.max(1, durationInFrames - 1));
  const t = phase * phase * (3 - 2 * phase);
  return <AbsoluteFill style={{background: 'radial-gradient(ellipse at 35% 36%,#523426,#181513 72%)'}}>
    <ThreeCanvas width={width} height={height} camera={{position: [2, 1.2, 4.5], fov: 46}}>
      <Camera phase={t}/>
      <ambientLight color="#ffe0bc" intensity={1.2}/>
      <spotLight color="#ffd3a0" position={[-3.1, 4.6, 3.5]} intensity={82} penumbra={.65}/>
      <pointLight color="#6e939b" position={[3, 1.3, -2.8]} intensity={28}/>
      <group rotation={[.13, -.24, -.12]} position={[0, -.08, 0]}>
        <mesh geometry={letter}>
          <meshStandardMaterial map={surface} bumpMap={surface} bumpScale={.055} roughness={.96}/>
        </mesh>
        <mesh geometry={cover} position={[-.04, .18 + t * .85, .27 + t * .57]} rotation={[-.52 * t, 0, .12 * t]}>
          <meshStandardMaterial map={surface} bumpMap={surface} bumpScale={.064} roughness={.96}/>
        </mesh>
        <mesh geometry={cover} position={[.02, -.08, -.27]}>
          <meshStandardMaterial color="#caa280" map={surface} bumpMap={surface} bumpScale={.066} roughness={.97}/>
        </mesh>
      </group>
    </ThreeCanvas>
  </AbsoluteFill>;
};
