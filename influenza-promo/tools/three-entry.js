// Bundled to assets/vendor/three-bundle.js (IIFE, global THREEX) so the composition can load
// Three.js with a classic <script> tag. Rebuild: npm run flu:vendor
export * from "three";
export { FontLoader, Font } from "three/examples/jsm/loaders/FontLoader.js";
export { TextGeometry } from "three/examples/jsm/geometries/TextGeometry.js";
export { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
export { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import helvetikerBold from "three/examples/fonts/helvetiker_bold.typeface.json";
export { helvetikerBold };
