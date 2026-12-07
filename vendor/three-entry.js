// 3D 캠퍼스(/3d)에서 쓰는 three.js 부분만 묶은 것. 다시 만들 때:
//   npm i three@0.187.0 esbuild@0.25
//   npx esbuild vendor/three-entry.js --bundle --minify --format=esm --legal-comments=inline --outfile=vendor/three-campus.min.js
export {
  WebGLRenderer, Scene, PerspectiveCamera, Color, Fog, Vector2, Vector3, Raycaster, Group, Mesh, InstancedMesh,
  BufferGeometry, BoxGeometry, PlaneGeometry, CylinderGeometry, ConeGeometry, SphereGeometry, CircleGeometry, RingGeometry,
  Float32BufferAttribute, MeshLambertMaterial, MeshBasicMaterial, MeshStandardMaterial, LineBasicMaterial, LineSegments, EdgesGeometry,
  HemisphereLight, DirectionalLight, AmbientLight, PointLight, CanvasTexture, RepeatWrapping, SRGBColorSpace, Object3D, Matrix4, Quaternion,
  PCFSoftShadowMap, DoubleSide, MathUtils, Shape, ShapeGeometry, ExtrudeGeometry, Box3, Sphere
} from "three";
export { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
