/* Original visual shell, backend results replace prototype output. */
(() => {
const token=document.querySelector('meta[name=heureka-token]').content;
const request=async(path,body)=>{
  const r=await fetch(path,{method:body?'POST':'GET',headers:{'X-Heureka-Token':token,'Content-Type':'application/json'},...(body?{body:JSON.stringify(body)}:{})});
  const out=await r.json();if(!r.ok)throw Error(out.error||r.statusText);return out;
};
const renderOriginal=show, supported=new Set(Array.from({length:24},(_,i)=>i)), results=new Map();
let selected=0, busy=false, history=[];
const causalExample=()=>{let t=[],z=[],y=[];for(let i=0;i<120;i++){let v=Math.sin(i*1.71),w=v+Math.cos(i*2.13);z.push(v);t.push(w);y.push(3*w+2*v+.03*Math.sin(i*3.77))}return {t,z,y,assume_dag:false}};
const dynamicsExample=()=>{let time=[],states=[];for(let i=0;i<181;i++){let t=i*.1;time.push(t);states.push([Math.exp(-.04*t)*Math.cos(t),Math.exp(-.04*t)*Math.sin(t)])}return {time,states}};
const templates={5:causalExample,6:dynamicsExample,7:()=>({replicates:3,seed:42}),9:causalExample,15:()=>({population:200,generations:50,replicates:8,initial_frequency:0.2,selection:0.1,seed:42}),12:()=>({id:history.find(h=>[1,2,3,4,5,6,7,8,9,10,11,13,14,22].includes(h.bench)&&h.status==='executado')?.id||''})};
const advanceHints={5:'Exemplo sintético. Confirme assume_dag=true apenas se aceitar Z→T, Z→Y, T→Y, linearidade e ausência de confundimento não medido.',6:'Exemplo sintético. Substitua time e states por trajetória própria.',7:'Plano fatorial: réplicas e seed.',9:'Mesmo DAG causal. Contraste linear, não contrafactual individual.',12:'ID da evidência offline determinística a reproduzir.',15:'Experimento Wright–Fisher simplificado: população, gerações, réplicas, frequência e seleção.'};
let advancedCache={};
function display(r){
  $('#result').textContent=r?JSON.stringify(r.result,null,2):supported.has(selected)?'Nenhuma operação executada nesta bancada.':'Backend ainda não conectado nesta bancada.';
  if(r){
    let rows=Object.entries(r.result).map(([k,v])=>[k,typeof v==='object'?JSON.stringify(v).slice(0,800):String(v)]);
    $('#details').innerHTML=table(['Resultado do backend','Valor'],rows);
    let drawn=false;
    function draw(caption,svg){$('#visual').innerHTML='<div class="visual-caption">'+esc(caption)+'</div>'+svg;drawn=true}
    if(selected===15&&r.result.mean_frequency)draw('Frequência alélica média por geração',plot(r.result.mean_frequency.map((v,i)=>[i,v]),'line'));
    if(r.result.test_predictions&&selected===4){
      const x=r.data.x.slice(-r.result.test_predictions.length);
      draw('Previsões do motor — conjunto reservado (RMSE abaixo)',plot(x.map((v,i)=>[v,r.result.test_predictions[i]]),'line'));
    }
    if(selected===6&&r.data.time)draw('Trajetória observada — estado x0 por tempo',plot(r.data.time.map((v,i)=>[v,r.data.states[i][0]]),'line'));
    if(selected===8&&r.result.distance)draw('Distância ideal (m) por tempo (s)',plot(r.result.time.map((v,i)=>[v,r.result.distance[i]]),'line'));
    if(selected===11&&r.result.residuals)draw('Resíduos no teste reservado',plot(r.result.residuals.map((v,i)=>[i,v]),'scatter'));
    if(selected===14&&r.result.train_rmse!==undefined)draw('Erro RMSE de treino e teste',bars([['Treino',r.result.train_rmse],['Teste',r.result.test_rmse]]));
    if(selected===16&&r.result.metrics)draw('RMSE dos candidatos no teste reservado',bars(Object.entries(r.result.metrics.rmse)));
    if([5,9].includes(selected)&&r.result.dag)draw('DAG assumido — não descoberto pelos dados','<svg viewBox="0 0 640 250"><defs><marker id="ca" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0 0L9 5L0 10Z" fill="#36ddf4"/></marker></defs><g stroke="#36ddf4" stroke-width="2" marker-end="url(#ca)" fill="none"><path d="M320 62L160 168"/><path d="M320 62L480 168"/><path d="M190 190H450"/></g><g fill="#14263a" stroke="#36ddf4"><rect x="250" y="15" width="140" height="46" rx="8"/><rect x="70" y="168" width="140" height="46" rx="8"/><rect x="450" y="168" width="140" height="46" rx="8"/></g><g fill="#edf5ff" text-anchor="middle" font-size="15"><text x="320" y="43">Confundidor Z</text><text x="140" y="196">Tratamento T</text><text x="520" y="196">Desfecho Y</text></g></svg>');
    if(!drawn)$('#visual').insertAdjacentHTML('afterbegin','<div class="visual-caption">Visualização de referência · resultado computacional abaixo</div>');
    $('#tableTitle').textContent='RESULTADO · '+r.status.toUpperCase()+' · '+r.id.slice(0,12);
  }else if(supported.has(selected)){
    $('#tableTitle').textContent='PRÉVIA — AINDA NÃO EXECUTADA NO BACKEND';
  }else{
    $('#details').innerHTML=table(['Estado','Limitação'],[['Planejamento','Sem simulador ou avaliação integrada']]);
    $('#tableTitle').textContent='PENDENTE DE INTEGRAÇÃO';
  }
  $('#cards').innerHTML=[['Observações',data.length],['Registros',history.length],['Estado',r?r.status:supported.has(selected)?'Preparação':'Pendente']].map(([a,b])=>'<div class="card"><small>'+esc(a)+'</small><b style="font-size:20px">'+esc(b)+'</b></div>').join('');
}
show=function(i){
  if(templates[selected]&&!$('#advanced').hidden)advancedCache[selected]=$('#advancedInput').value;
  selected=i;renderOriginal(i);$('#advanced').hidden=!templates[i];
  if(templates[i]){$('#advancedInput').value=advancedCache[i]||JSON.stringify(templates[i](),null,1);$('#advancedHint').textContent=advanceHints[i]}
  display(results.get(i));document.querySelector('nav .primary').disabled=busy||!supported.has(i);
};
run=async function(){
  if(busy||!supported.has(selected))return;
  const bench=selected, mode=$('#engineMode').value;
  if([4,5,6,9].includes(bench)&&mode!=='fallback'&&!confirm('O modo escolhido pode inicializar bibliotecas externas (Julia/PySR) e demorar. Continuar?'))return;
  busy=true;document.querySelector('nav .primary').disabled=true;$('#status').textContent='Executando no backend…';
  try{
    const input=templates[bench]?JSON.parse($('#advancedInput').value):[0,17,18,19,20,21,23].includes(bench)?{}:{x:data.map(a=>a[0]),y:data.map(a=>a[1])};
    const r=await request('/api/run',{bench,data:input,mode,note:$('#note').value});results.set(bench,r);
    history=await request('/api/history');if(selected===bench)display(r);
    $('#status').textContent=r.status==='executado'?'Registro persistido · '+r.id.slice(0,12):'Falha registrada · '+r.id.slice(0,12);
  }catch(e){$('#result').textContent='Erro: '+e.message;$('#status').textContent='Operação não concluída'}
  finally{busy=false;document.querySelector('nav .primary').disabled=!supported.has(selected)}
};
exportRun=async function(){
  try{
    history=await request('/api/history');
    const records=await Promise.all(history.slice(0,50).map(async h=>({id:h.id,created:h.created,...await request('/api/evidence/'+h.id)})));
    let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify({schema:1,records,note:$('#note').value},null,2)],{type:'application/json'}));a.download='heureka-evidencias.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  }catch(e){$('#result').textContent='Erro de exportação: '+e.message}
};
const importOriginal=$('#file').onchange;
$('#file').onchange=async e=>{results.clear();await importOriginal(e);if($('#status').textContent.startsWith('CSV importado'))$('#dataSource').textContent='CSV importado · '+data.length+' linhas; origem fornecida pelo usuário.'};
reset=function(){if(confirm('Reiniciar a tela e restaurar o exemplo? O SQLite será preservado.'))location.reload()};
request('/api/history').then(h=>{history=h;show(0)}).catch(e=>{$('#result').textContent='Backend indisponível: '+e.message;document.querySelector('nav .primary').disabled=true});
show(0);
})();
