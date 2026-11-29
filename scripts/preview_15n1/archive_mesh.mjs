import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { join, resolve } from 'node:path';

const [modules, threeBuild, work, frames] = process.argv.slice(2);
const require = createRequire(join(resolve(modules), 'package.json'));
const puppeteer = require('puppeteer-core');
const width = 540;
const height = 960;

const pageSource = `<!doctype html><html lang="tr"><meta charset="utf-8">
<style>body {margin:0;overflow:hidden;background:#1f1711}</style>
<script type="module">
import * as THREE from '/three.module.js';
const depth = await (await fetch('/depth.json')).json();
const source = await new THREE.TextureLoader().loadAsync('/photo.jpg');
source.colorSpace = THREE.SRGBColorSpace;
source.anisotropy = 4;
const renderer = new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setSize(${width},${height});
document.body.appendChild(renderer.domElement);
const gl = renderer.getContext();
const info = gl.getExtension('WEBGL_debug_renderer_info');
const gpu = info ? gl.getParameter(info.UNMASKED_RENDERER_WEBGL) : '';
const scene = new THREE.Scene();
scene.background = new THREE.Color('#1f1711');
const camera = new THREE.PerspectiveCamera(34,${width}/${height},.1,20);
const geo = new THREE.PlaneGeometry(2.04*${width}/${height},2.04,depth.width-1,depth.height-1);
const vertices = geo.getAttribute('position');
for (let i=0;i<vertices.count;i++) vertices.setZ(i,(depth.values[i]-.5)*.17);
scene.add(new THREE.Mesh(geo,new THREE.MeshBasicMaterial({map:source})));
window.renderArchiveFrame = value => {
  camera.position.set(-.074+.148*value,.038-.05*value,3.02-.17*value);
  camera.lookAt(.018-.032*value,.012,0);
  renderer.render(scene,camera);
};
window.renderArchiveFrame(0);
window.archiveRuntime={renderer:gpu,three:THREE.REVISION,depthVertices:vertices.count};
</script></html>`;

const routes = new Map([
  ['/', ['text/html; charset=utf-8', Buffer.from(pageSource)]],
  ['/photo.jpg', ['image/jpeg', await readFile(join(work,'photo.jpg'))]],
  ['/depth.json', ['application/json', await readFile(join(work,'depth.json'))]],
]);
for (const name of ['three.module.js', 'three.core.js']) {
  routes.set('/'+name, ['text/javascript', await readFile(join(threeBuild,name))]);
}
const server = createServer((req,res) => {
  if (!routes.has(req.url)) {res.writeHead(404);res.end();return;}
  const [type,body] = routes.get(req.url);
  res.writeHead(200,{'content-type':type});res.end(body);
});
await new Promise(ok=>server.listen(0,'127.0.0.1',ok));
const local = 'http://127.0.0.1:'+server.address().port;
let browser;
try {
  browser = await puppeteer.launch({executablePath:process.env.HYPERFRAMES_BROWSER_PATH || '/usr/bin/chromium',headless:true,
    env:{...process.env,LIBGL_ALWAYS_SOFTWARE:'1',DO_NOT_TRACK:'1'},
    args:['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking',
      '--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const tab = await browser.newPage();
  await tab.setViewport({width,height,deviceScaleFactor:1});
  await tab.setRequestInterception(true);
  tab.on('request', req => req.url().startsWith(local+'/') ? req.continue() : req.abort());
  await tab.goto(local,{waitUntil:'networkidle0'});
  await tab.waitForFunction('window.archiveRuntime', {timeout:15000});
  const receipt = await tab.evaluate(()=>window.archiveRuntime);
  if (!/SwiftShader|llvmpipe/i.test(receipt.renderer)) throw new Error('Software WebGL was not confirmed');
  for (let n=0;n<Number(frames);n++) {
    await tab.evaluate(n=>window.renderArchiveFrame(n),n/(Number(frames)-1));
    await tab.screenshot({path:join(work,`frame-${String(n).padStart(4,'0')}.jpg`), quality:94});
  }
  console.log(JSON.stringify({...receipt, frames:Number(frames), width,height}));
} finally {
  if (browser) await browser.close();
  server.close();
}
