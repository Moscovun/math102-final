// every $formula$ in the data must compile
const katex=require(__dirname+'/../vendor/katex/katex.min.js'),fs=require('fs');const [D,T]=JSON.parse(fs.readFileSync(process.argv[2]));let n=0,bad=0;
const c=(s,w)=>{if((s.split('$').length%2)==0){bad++;console.log('odd $',w,s)}s.split('$').forEach((p,i)=>{if(i%2){n++;try{katex.renderToString(p,{strict:'ignore'})}catch(e){bad++;console.log(w,p,e.message)}}else if(/\\[a-z]|\^|_\{/.test(p)){bad++;console.log('raw tex',w,p)}})};
D.forEach(q=>[q.q,...q.o,q.x,q.w||''].forEach(s=>c(s,q.id)));T.forEach(t=>{[...t.g,...t.z,...t.w,...t.c,...t.d.flat(),...t.k.flat()].forEach(s=>c(s,t.id));t.b.forEach(([k,s])=>k=='F'?c('$'+s+'$',t.id):k=='E'||k=='V'?0:[].concat(s).forEach(x=>c(x,t.id)))});console.log(n,'formulas',bad,'bad');
