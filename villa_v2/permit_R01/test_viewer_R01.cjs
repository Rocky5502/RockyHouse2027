const fs=require('fs'),vm=require('vm'),assert=require('assert');
let poly=[],path=[],ctx={setTransform(){},clearRect(){poly=[]},beginPath(){path=[]},moveTo(x,y){path.push([x,y])},lineTo(x,y){path.push([x,y])},closePath(){},fill(){poly.push('<polygon fill="'+ctx.fillStyle+'" stroke="#53615b" stroke-width=".35" points="'+path.map(a=>a.join(',')).join(' ')+'"/>')},stroke(){}};
const canvas={getContext:()=>ctx,addEventListener(){}},stage={getBoundingClientRect:()=>({width:960,height:720})},dummy={setAttribute(){},addEventListener(){}};
const sandbox={document:{querySelector:s=>s==='#model'?canvas:s==='#stage'?stage:{...dummy},querySelectorAll:()=>[]},window:{addEventListener(){}},devicePixelRatio:1};
vm.createContext(sandbox);vm.runInContext(fs.readFileSync('Villa_3D_R01.html','utf8').split('<script>')[1].split('</script>')[0],sandbox);
for(const v of ['all','ground','upper']){sandbox.choose(v);assert(poly.length>100);assert(!poly.join('').includes('NaN'));fs.writeFileSync('test_'+v+'.svg','<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 720"><rect width="960" height="720" fill="#f1f1e8"/>'+poly.join('')+'</svg>');console.log(v,poly.length)}
