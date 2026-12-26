// @ts-nocheck
// Pós comum (igual ao Piloto): MSAA, oclusão (GTAO), saída sRGB + ACES. Os shaders toon escrevem cor linear.
import * as THREE from 'three';
import {EffectComposer} from 'three/examples/jsm/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/examples/jsm/postprocessing/RenderPass.js';
import {GTAOPass} from 'three/examples/jsm/postprocessing/GTAOPass.js';
import {BokehPass} from 'three/examples/jsm/postprocessing/BokehPass.js';
import {OutputPass} from 'three/examples/jsm/postprocessing/OutputPass.js';
export function makeComposer(gl, scene, camera, size, {ao = true, bokeh = false} = {}) {
  const W = size.width * gl.getPixelRatio(), H = size.height * gl.getPixelRatio();
  const rt = new THREE.WebGLRenderTarget(W, H, {samples: 4, type: THREE.HalfFloatType});
  const c = new EffectComposer(gl, rt);
  c.addPass(new RenderPass(scene, camera));
  if (ao) {
    const p = new GTAOPass(scene, camera, W, H);
    p.updateGtaoMaterial({radius: 0.5, distanceExponent: 1.5, thickness: 1.0, scale: 1.0, samples: 16});
    p.blendIntensity = 0.8;
    c.addPass(p);
  }
  if (bokeh) { c.bokeh = new BokehPass(scene, camera, {focus: 6, aperture: 0.0014, maxblur: 0.004}); c.addPass(c.bokeh); }
  c.addPass(new OutputPass());
  return c;
}
