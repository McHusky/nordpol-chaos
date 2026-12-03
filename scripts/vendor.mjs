import {mkdir,copyFile,readdir} from 'node:fs/promises';
await mkdir('public/vendor',{recursive:true});
await copyFile('node_modules/babylonjs/babylon.js','public/vendor/babylon.js');
await copyFile('third-party/BABYLON-LICENSE.txt','public/vendor/BABYLON-LICENSE.txt');
await copyFile('node_modules/babylonjs/package.json','public/vendor/BABYLON-PACKAGE.json');
for(const name of await readdir('node_modules/babylonjs')){
 if(/^(license|notice|copyright)(\.|$)/i.test(name))await copyFile('node_modules/babylonjs/'+name,'public/vendor/upstream-'+name);
}
// rc.10: two rounded open-source fonts (SIL Open Font License 1.1), Latin subset only.
// They are served locally like Babylon; style.css falls back to system fonts without them.
await mkdir('public/vendor/fonts',{recursive:true});
for(const font of ['fredoka','nunito']){
 const dir=`node_modules/@fontsource-variable/${font}`;
 await copyFile(`${dir}/files/${font}-latin-wght-normal.woff2`,`public/vendor/fonts/${font}.woff2`);
 await copyFile(`${dir}/LICENSE`,`public/vendor/fonts/${font.toUpperCase()}-OFL.txt`);
}
