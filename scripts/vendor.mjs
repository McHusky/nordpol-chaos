import {mkdir,copyFile,readdir} from 'node:fs/promises';
await mkdir('public/vendor',{recursive:true});
await copyFile('node_modules/babylonjs/babylon.js','public/vendor/babylon.js');
await copyFile('third-party/BABYLON-LICENSE.txt','public/vendor/BABYLON-LICENSE.txt');
await copyFile('node_modules/babylonjs/package.json','public/vendor/BABYLON-PACKAGE.json');
for(const name of await readdir('node_modules/babylonjs')){
 if(/^(license|notice|copyright)(\.|$)/i.test(name))await copyFile('node_modules/babylonjs/'+name,'public/vendor/upstream-'+name);
}
