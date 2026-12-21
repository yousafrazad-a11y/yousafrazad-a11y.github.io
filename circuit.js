/*
 * Independent illustration. Replace this file to change the example.
 * Mount an element in #circuit. Only the CSS variables from theme.css are shared.
 * These are illustrative masks, not measured head assignments from the paper.
 */
(() => {
  'use strict';
  const host = document.getElementById('circuit');
  if (!host) return;
  const view = host.attachShadow({mode:'open'});
  const roles = ['A','B','C'];
  const ink = ['var(--blue)','var(--teal)','var(--accent)'];
  // Entry [role][head] is 1 when the head is kept for the role.
  const masks = [[1,1,0],[0,0,1],[0,1,1]];
  const loc = [66, 204, 342];
  let words = ['Alice','likes','James'];
  let roleAware = true;
  let selected = null;
  view.innerHTML = `
    <style>
      :host{display:block;container-type:inline-size;color:var(--ink);font-family:DM,Arial,sans-serif}
      *{box-sizing:border-box}
      figure{margin:0;padding:19px 22px 17px;background:var(--tint);border:1px solid #d6dfea;border-radius:15px}
      .top,.switch,.legend,.heads,.tokens,.controls,.swap,.key{display:flex;align-items:center}
      .top,.legend,.controls{justify-content:space-between}
      .top{gap:8px;flex-wrap:wrap;margin-bottom:14px}
      h2{margin:0;letter-spacing:-.025em;font:700 17px/1.32 DM,sans-serif}
      .tag{font:400 12px DM,Arial,sans-serif;color:var(--quiet)}
      button{appearance:none;cursor:pointer;font:700 13px/1.2 DM,sans-serif;background:none;color:var(--blue);border:0;padding:0}
      button:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
      .controls{gap:5px;flex-wrap:wrap}
      .switch{padding:3px;background:#dfe7f2;border-radius:7px}
      .switch button{color:#3f536f;padding:8px 12px;border-radius:5px}
      .switch button[aria-pressed=true]{background:#fff;color:var(--blue);box-shadow:0 1px 3px #13294720}
      .swap{gap:6px;padding:9px 0}
      .swap:hover{text-decoration:underline;text-underline-offset:3px}
      .graph{padding:0 1px;margin:17px 0 13px}
      .tokens,.heads{display:grid;grid-template-columns:repeat(3,1fr);margin-inline:-.74%;text-align:center}
      .word{font:400 24px/1.2 var(--serif);letter-spacing:-.03em}
      .role{font:700 12px/1.4 DM,sans-serif;margin:6px auto 0;display:block;width:fit-content;padding:3px 12px;border-radius:50px;
       background:color-mix(in srgb,currentColor 9%,white);border:1px solid color-mix(in srgb,currentColor 32%,white)}
      .paths{width:100%;display:block;height:clamp(71px,19cqw,100px);overflow:visible}
      .heads button{background:white;width:fit-content;margin:auto;display:flex;align-items:center;gap:7px;border:1px solid #b7c7dd;border-radius:6px;padding:8px 13px;color:var(--ink)}
      .heads button::before{display:block;content:"";width:7px;height:7px;background:var(--ink);border-radius:50%}
      .heads button:hover,.heads button[aria-pressed=true]{color:white;background:var(--ink);border-color:var(--ink)}
      .heads button:hover::before,.heads button[aria-pressed=true]::before{background:white}
      .legend{border-top:1px solid #d2dce9;padding-top:11px;line-height:1.3;font-size:12px;color:var(--quiet)}
      .key{gap:7px}
      .key:before,.dash{width:19px;display:inline-block;content:"";border-top:2px solid var(--blue)}
      .dash{border-top:2px dashed #8f9db0;margin-left:9px}
      .count{font-weight:700;color:var(--ink);font-variant-numeric:tabular-nums}
      figcaption{margin-top:9px;min-height:2.9em;font-size:14.5px;color:var(--body);line-height:1.45;text-wrap:pretty}
      figcaption b{color:var(--ink)}
      @media(prefers-reduced-motion:no-preference){
        .heads button,.switch button{transition:background .15s,color .15s}
        .changed .word{animation:appear .22s ease-out}
        @keyframes appear{from{transform:translateY(-3px)}}
      }
      @container(max-width:420px){
        figure{padding:16px 13px;border-radius:11px}
        h2{font-size:16px}
        .tag{font-size:11.5px}
        .word{font-size:21px}
        .switch button{font-size:12px;padding:8px}
        .swap{font-size:12px;gap:4px}
        .heads button{padding:8px 10px;gap:5px;font-size:12px}
        figcaption{font-size:14px}
      }
      @container(max-width:350px){
        .top{gap:5px}
        .swap svg{display:none}
        .switch button{font-size:11.5px;padding:8px 6px}
        .swap{font-size:11.5px}
        .role{font-size:11px;padding:3px 8px}
        .heads button{padding:8px 9px}
        .heads button::before{display:none}
        .key{gap:4px}
        .dash{margin-left:3px}
        .key:before,.dash{width:12px}
        .legend{font-size:11px}
      }
      @container(max-width:305px){
        .tag{font-size:11px}
        .controls{gap:5px}
        .swap{padding-inline:3px}
        .switch button{font-size:11px;padding:8px 5px}
        .swap{font-size:11px}
      }
    </style>
    <figure aria-labelledby="figure-title">
      <div class="top"><h2 id="figure-title">Role-aware circuit discovery</h2><span class="tag">Toy example</span></div>
      <div class="controls">
        <div role="group" aria-label="Pruning method" class="switch">
          <button type="button" id="shared" aria-pressed="false">Shared mask</button>
          <button type="button" id="aware" aria-pressed="true">Role-aware</button>
        </div>
        <button type="button" class="swap"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 20 20" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" fill="none"><path d="M2 6h15l-4-4M18 14H3l4 4"/></svg>Swap names</button>
      </div>
      <div class="graph">
        <div class="tokens"></div>
        <svg class="paths" viewBox="0 0 408 100" preserveAspectRatio="none" role="img" aria-label="Token roles and attention heads"></svg>
        <div class="heads" role="group" aria-label="Select a head to trace its use. Select it again to show all heads.">
          <button type="button" aria-pressed="false">Head 1</button>
          <button type="button" aria-pressed="false">Head 2</button>
          <button type="button" aria-pressed="false">Head 3</button>
        </div>
      </div>
      <div class="legend"><span class="key">Kept <span class="dash"></span>Pruned</span><span class="count"></span></div>
      <figcaption aria-live="polite" aria-atomic="true"></figcaption>
    </figure>`;
  const $ = q=>view.querySelector(q);
  const heads=[...view.querySelectorAll('.heads button')];
  function render() {
    $('#shared').setAttribute('aria-pressed',String(!roleAware));
    $('#aware').setAttribute('aria-pressed',String(roleAware));
    const mask=roleAware?masks:masks.map(()=>[1,1,1]);
    const count=mask.flat().reduce((n,v)=>n+v,0);
    $('.tokens').innerHTML=words.map((word,i)=>
       `<div><div class="word">${word}</div><span class="role" style="color:${roleAware?ink[i]:'var(--blue)'}">${roleAware?'Role '+roles[i]:'Shared'}</span></div>`
    ).join('');
    const paths=[];
    for (const [i,x] of loc.entries()) {
      for (const [j,dest] of loc.entries()) {
        const kept=mask[i][j]===1;
        const color=kept?(roleAware?ink[i]:'var(--blue)'):'#98a8bf';
        const dim=selected!==null&&selected!==j;
        const start=x+(j-1)*9;
        const end=dest+(i-1)*9;
        const d=`M${start} 0 C${start} 48 ${end} 52 ${end} 100`;
        const width=kept?(roleAware?2.5:1.9):1.35;
        paths.push({z: (dim?0:2)+Number(kept),svg:`<g opacity="${dim ? .1 : 1}">
          ${kept?`<path d="${d}" stroke="var(--tint)" stroke-width="6" vector-effect="non-scaling-stroke"/>`:''}
          <path d="${d}" stroke="${color}" stroke-width="${width}" vector-effect="non-scaling-stroke" ${kept?'':'stroke-dasharray="4 5"'}/>
          ${kept?`<circle cx="${start}" cy="2" r="2.7" fill="${color}"/><circle cx="${end}" cy="98" r="2.7" fill="${color}"/>`:''}</g>`});
      }
    }
    $('.paths').innerHTML='<g fill="none">'+paths.sort((a,b)=>a.z-b.z).map(p=>p.svg).join('')+'</g>';
    const uses=j=>words.filter((_,i)=>mask[i][j]);
    $('.paths').setAttribute('aria-label',heads.map((_,j)=>'Head '+(j+1)+' kept for '+uses(j).join(', ')).join('. '));
    $('.count').textContent=count+' of 9 uses kept';
    heads.forEach((btn,j)=>btn.setAttribute('aria-pressed',String(selected===j)));
    let caption;
    if(!roleAware) caption='A shared mask keeps the same heads at every token. Here, all three heads are needed somewhere.';
    else caption=`<b>Head 1</b> follows Role A. Here, only “${words[0]}” uses it. Select any head to trace which tokens use it.`;
    if (selected!==null) {
      const kept=uses(selected);
      const pruned=words.filter((_,i)=>!mask[i][selected]);
      const quote=ws=>ws.map(w=>'“'+w+'”').join(' and ');
      caption=`<b>Head ${selected+1}</b> is kept for `+(pruned.length?quote(kept)+' and pruned for '+quote(pruned)+'.':'all three tokens. A shared mask applies the same decision everywhere.');
    }
    $('figcaption').innerHTML=caption;
  }
  $('#shared').onclick=()=>{roleAware=false;render()};
  $('#aware').onclick=()=>{roleAware=true;render()};
  $('.swap').onclick=()=>{
    words.reverse();
    render();
    $('.tokens').classList.add('changed');
    setTimeout(()=>$('.tokens').classList.remove('changed'),250);
  };
  heads.forEach((btn,i)=>btn.onclick=()=>{selected=selected===i?null:i;render()});
  render();
})();
