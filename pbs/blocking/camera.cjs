// Three.js world-to-screen reference. Camera orbit is around the vehicle.
const THREE = require(process.argv[2]);
const cfg=JSON.parse(require('fs').readFileSync(0,'utf8'));
const camera=new THREE.PerspectiveCamera(cfg.lens_deg,16/9,0.1,300);
const result=[];
for(const {yaw,height,distance,points} of cfg.frames){
  camera.position.set(Math.sin(yaw)*distance,height,Math.cos(yaw)*distance);
  camera.lookAt(0,0.9,0);
  camera.updateMatrixWorld(true);
  result.push(points.map(([x,y,z])=>{
    const v=new THREE.Vector3(x,y,z).project(camera);
    return v.z< -1 || v.z>1 ? null : [(v.x+1)*240,(1-v.y)*135];
  }));
}
process.stdout.write(JSON.stringify(result));
