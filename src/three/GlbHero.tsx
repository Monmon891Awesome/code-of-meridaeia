// Plays a hero from a rigged glTF/GLB model (made in Blender or taken from a
// free pack) using the same animation controller as the shape-built heroes.
// If the file is still loading, or fails to load, the shape-built hero shows.
import { Component, Suspense, useMemo, useRef, type ReactNode } from 'react';
import { useFrame } from '@react-three/fiber';
import { frozen } from './clock';
import { useAnimations, useGLTF } from '@react-three/drei';
import * as THREE from 'three';
import { clone } from 'three/examples/jsm/utils/SkeletonUtils.js';
import { DURATION, damp, kf, now, type AnimName, type Ctl } from './kit';

interface Clip { name: string; once?: boolean; speed?: number }

export interface GlbHeroCfg {
  url: string;
  /** Scale that makes the model the same height as the shape-built heroes. */
  scale: number;
  /** Which clip inside the file plays for each game animation. */
  clips: Record<AnimName, Clip>;
}

/**
 * Grom: armored orc built from Adrian's sketch on the KayKit "Barbarian" rig and axe
 * (CC0, Kay Lousberg). Rebuild with tools/grom-model/build_grom.py. See public/assets/models/CREDITS.md.
 */
export const GROM_GLB: GlbHeroCfg = {
  url: '/assets/models/grom-orc.glb',
  // The helmet is lower than the old horned hat, so scale up to keep the same head height.
  scale: 1.1,
  clips: {
    idle: { name: '2H_Melee_Idle' },
    spawn: { name: '2H_Melee_Idle' },
    // Sped up so the axe lands at the moment the game shows the hit (about 0.45 s).
    attack: { name: '2H_Melee_Attack_Chop', once: true, speed: 1.55 },
    cast: { name: '2H_Melee_Attack_Chop', once: true, speed: 1.55 },
    hit: { name: 'Hit_A', once: true, speed: 1.2 },
    block: { name: 'Block', once: true, speed: 1.5 },
    death: { name: 'Death_A', once: true },
    down: { name: 'Death_A', once: true },
    victory: { name: 'Cheer' },
  },
};

useGLTF.preload(GROM_GLB.url);

function GlbBody({ cfg, ctl, twist }: { cfg: GlbHeroCfg; ctl: Ctl; twist: number }) {
  const { scene, animations } = useGLTF(cfg.url);
  // Each copy needs its own skeleton, so clone with SkeletonUtils.
  const model = useMemo(() => {
    const copy = clone(scene);
    copy.traverse((o) => {
      if ((o as THREE.Mesh).isMesh) { o.castShadow = true; o.receiveShadow = true; }
    });
    return copy;
  }, [scene]);
  const root = useRef<THREE.Group>(null);
  const { actions, mixer } = useAnimations(animations, root);
  const shown = useRef<{ state: AnimName; t0: number } | null>(null);
  const current = useRef<THREE.AnimationAction | null>(null);

  useFrame((_, rawDelta) => {
    const dt = frozen() ? 0 : Math.min(rawDelta, 0.05);
    const time = now();
    mixer.timeScale = frozen() ? 0 : 1;
    const length = DURATION[ctl.state];
    if (length !== undefined && time - ctl.t0 > length) {
      ctl.state = ctl.rest;
      ctl.t0 = time;
    }

    // Start the matching clip whenever the game asks for a new animation.
    if (!shown.current || shown.current.state !== ctl.state || shown.current.t0 !== ctl.t0) {
      shown.current = { state: ctl.state, t0: ctl.t0 };
      const clip = cfg.clips[ctl.state];
      const next = actions[clip.name];
      if (next) {
        next.reset();
        next.setLoop(clip.once ? THREE.LoopOnce : THREE.LoopRepeat, Infinity);
        next.clampWhenFinished = !!clip.once;
        next.timeScale = clip.speed ?? 1;
        if (current.current && current.current !== next) next.crossFadeFrom(current.current, 0.15, false);
        next.play();
        current.current = next;
      }
    }

    // Whole-body moves the clips don't cover, matching the shape-built heroes:
    // lunge toward the target, pop in on spawn, shrink away on death.
    const t = time - ctl.t0;
    let z = 0, y = 0, s = 1;
    if (ctl.state === 'attack') z = kf(t, [[0, 0], [0.3, ctl.reach], [0.58, ctl.reach], [0.98, 0]]);
    if (ctl.state === 'spawn') {
      s = kf(t, [[0, 0.001], [0.5, 1.12], [0.85, 1]]);
      y = kf(t, [[0, -0.7], [0.5, 0.15], [0.85, 0]]);
    }
    if (ctl.state === 'death') s = kf(t, [[0, 1], [0.75, 1], [1.5, 0.001]]);
    const r = root.current;
    if (r) {
      r.position.z = damp(r.position.z, z, 26, dt);
      r.position.y = damp(r.position.y, y, 22, dt);
      const scale = damp(r.scale.x / cfg.scale, s, 18, dt) * cfg.scale;
      r.scale.setScalar(Math.max(scale, 0.0001));
      r.visible = scale > 0.02 * cfg.scale;
    }
  });

  return (
    <group ref={root} scale={cfg.scale}>
      <group rotation={[0, twist, 0]}>
        <primitive object={model} />
      </group>
    </group>
  );
}

/** Shows the fallback instead of crashing the scene if the model can't load. */
class ModelBoundary extends Component<{ fallback: ReactNode; children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  render() { return this.state.failed ? this.props.fallback : this.props.children; }
}

export function GlbHero({ cfg, ctl, twist = 0, fallback }: { cfg: GlbHeroCfg; ctl: Ctl; twist?: number; fallback: ReactNode }) {
  return (
    <ModelBoundary fallback={fallback}>
      <Suspense fallback={fallback}>
        <GlbBody cfg={cfg} ctl={ctl} twist={twist} />
      </Suspense>
    </ModelBoundary>
  );
}
