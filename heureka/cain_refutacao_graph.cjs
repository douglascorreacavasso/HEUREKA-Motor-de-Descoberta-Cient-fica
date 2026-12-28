"use strict";
const G=require("./cain24/R17/motores/grafo_aprendizado.js");
let s="";process.stdin.setEncoding("utf8");process.stdin.on("data",x=>{s+=x;if(s.length>10000000)process.exit(2)});
const bases=new Set(["quadratic","cubic","absolute","sine","tanh"]);
process.stdin.on("end",()=>{const g=new G("heureka-cain-refutacao",{armazenamento:null,tarefa:"teste-prospectivo"});
for(const e of JSON.parse(s)){
if(!/^[0-9a-f]{64}$/.test(e.id)||e.path.length!==2||e.path[0]===e.path[1]||!e.path.every(x=>bases.has(x))||typeof e.ok!=="boolean")throw Error("invalid");
g.registrar("refutacao-linear",e.path[0],"base-composta",e.ok,1,null,e.id+"-0");
g.registrar("base-composta",e.path[1],"teste-prospectivo",e.ok,1,null,e.id+"-1");
}console.log(JSON.stringify(g.exportarJson()));});
