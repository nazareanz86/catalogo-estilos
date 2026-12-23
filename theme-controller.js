(function(){
  const IDS=['modal-sub','prompt-modal','modal-preview','modal-preview-modo'];
  const modo=localStorage.getItem('catalogo_theme_mode')||'dark';
  if(modo==='light')document.body.classList.add('light-mode');
  else document.body.classList.remove('light-mode');

  const getAb=()=>IDS.map(id=>document.getElementById(id)).filter(m=>m&&(m.style.display==='flex'||m.style.display==='block'));
  const sync=()=>{const on=getAb().length>0;document.documentElement.classList.toggle('modal-lock-activo',on);document.body.classList.toggle('modal-lock-activo',on);};
  const cerrar=m=>{if(!m)return;const x=Array.from(m.querySelectorAll('button')).find(b=>/^[✕✖×xX]$/.test((b.textContent||'').trim())||/^Cerrar$/i.test((b.textContent||'').trim()));if(x&&typeof x.onclick==='function'){try{x.onclick.call(x);}catch(e){}}m.style.display='none';sync();};

  window.addEventListener('wheel',function(e){
    const ab=getAb();if(!ab.length)return;
    const m=ab[ab.length-1],card=m.firstElementChild;
    if(!card||!card.contains(e.target)){e.preventDefault();return;}
    let sc=e.target;
    while(sc&&sc!==m){const st=window.getComputedStyle(sc);if((st.overflowY==='auto'||st.overflowY==='scroll')&&sc.scrollHeight>sc.clientHeight)break;sc=sc.parentElement;}
    if(!sc||sc===m){e.preventDefault();return;}
    if((sc.scrollTop<=0&&e.deltaY<0)||(Math.ceil(sc.scrollTop+sc.clientHeight)>=sc.scrollHeight&&e.deltaY>0))e.preventDefault();
  },{passive:false,capture:true});

  function init(){
    if(!document.getElementById('theme-toggle-btn')){
      const btn=document.createElement('button');btn.id='theme-toggle-btn';btn.type='button';
      btn.textContent=modo==='light'?'🌙 Modo Oscuro':'☀️ Cristal Claro';
      btn.addEventListener('click',()=>{localStorage.setItem('catalogo_theme_mode',modo==='light'?'dark':'light');window.location.reload();});
      document.body.appendChild(btn);
    }
    IDS.forEach(id=>{
      const m=document.getElementById(id);if(!m||m.dataset.hk)return;m.dataset.hk='1';
      m.addEventListener('click',e=>{if(e.target===m)cerrar(m);});
      m.querySelectorAll('button').forEach(b=>{const t=(b.textContent||'').trim();if(/^[✕✖×xX]$/.test(t)||/^Cerrar$/i.test(t))b.addEventListener('click',()=>setTimeout(()=>cerrar(m),15));});
      new MutationObserver(sync).observe(m,{attributes:true,attributeFilter:['style']});
    });
    document.querySelectorAll('button').forEach(btn=>{
      if(btn.closest('[id*="modal"],[class*="modal"]'))return;
      const txt=(btn.textContent||'').replace(/\s+/g,' ').trim();
      if((/Estilos HyperFrames/i.test(txt)!==/AutoCaptions DaVinci/i.test(txt))&&btn.offsetHeight>=24&&btn.offsetHeight<=85&&txt.length<=35){btn.classList.add('tab-clave-grande');if(btn.parentElement)btn.parentElement.classList.add('fila-tabs-claves-separada');}
      if(/AutoCaptions DaVinci/i.test(txt)&&txt.length<35&&!btn.dataset.acH){btn.dataset.acH='1';btn.addEventListener('click',()=>{if(typeof window.filtrarSubsAutoCaptions==='function')window.filtrarSubsAutoCaptions(true);});}
      if(/Estilos HyperFrames/i.test(txt)&&txt.length<35&&!btn.dataset.hfH){btn.dataset.hfH='1';btn.addEventListener('click',()=>{if(typeof window.filtrarSubsAutoCaptions==='function')window.filtrarSubsAutoCaptions(false);});}
    });
    if(modo==='light'){
      document.querySelectorAll('section,.card,.style-card,div,h1,h2,h3,p,button').forEach(el=>{
        if(el.closest('[id*="modal"],[class*="modal"]'))return;
        const txt=(el.textContent||'').replace(/\s+/g,' ').trim(),st=el.getAttribute('style')||'';
        if((el.classList.contains('card')||el.classList.contains('style-card')||el.tagName==='SECTION')&&!/linear-gradient/i.test(st))el.classList.add('lm-panel');
        if((/Escaner de Video de Referencia/i.test(txt)||/Combinador de Fuentes y Subt/i.test(txt))&&el.offsetHeight>250&&el.offsetWidth<780){el.classList.add('lm-panel');if(el.parentElement&&el.parentElement.offsetWidth<800)el.parentElement.classList.add('lm-panel');}
        if(/^Escaner de Video de Referencia$/i.test(txt)&&el.children.length<=1){let box=el.parentElement;while(box&&box.parentElement&&box.offsetHeight<95&&!/ELEGIR VIDEO/i.test(box.parentElement.textContent||''))box=box.parentElement;if(box&&box.offsetHeight>=40&&box.offsetHeight<=135){box.style.setProperty('background','linear-gradient(135deg,#2563eb 0%,#3b82f6 55%,#6366f1 100%)','important');box.style.setProperty('border-radius','14px','important');box.style.setProperty('padding','12px 16px','important');box.querySelectorAll('*').forEach(c=>c.style.setProperty('color','#fff','important'));}}
        if(/^Vista previa en vivo \+ guardado en localStorage$/i.test(txt)&&el.children.length===0){let hb=el.parentElement;while(hb&&hb.parentElement&&!/Combinador de Fuentes/i.test(hb.textContent||''))hb=hb.parentElement;if(hb&&hb.offsetHeight<140){hb.style.setProperty('background','linear-gradient(135deg,#e11d48 0%,#f43f5e 48%,#f97316 100%)','important');hb.style.setProperty('border-radius','14px','important');hb.style.setProperty('padding','14px 18px','important');hb.querySelectorAll('*').forEach(c=>c.style.setProperty('color','#fff','important'));}}
        if(/Guardar Combinaci/i.test(txt)&&el.tagName==='BUTTON'){el.style.setProperty('background','linear-gradient(135deg,#e11d48 0%,#f43f5e 48%,#f97316 100%)','important');el.style.setProperty('color','#fff','important');}
        if((/ELEGIR VIDEO DE REFERENCIA/i.test(txt)||/Sube un video para detectar/i.test(txt)||/O escribe nombres personalizados/i.test(txt)||(txt.includes('Tamaño')&&txt.includes('Interlineado')&&txt.includes('Trazo')))&&el.offsetHeight>35&&el.offsetHeight<150&&el.offsetWidth<740)el.classList.add('lm-subbox');
        if((/Copiar a Claude (Code|Chat)/i.test(txt)&&el.offsetHeight>20&&el.offsetHeight<65&&el.children.length<=3)||(/(Tamaño|Interlineado|Espaciado|Trazo|^B$|^I$|^AA$)/i.test(txt)&&el.offsetHeight>20&&el.offsetHeight<52&&el.children.length<=3&&txt.length<=18)){if(!/rgb\(\s*(2|14|37|59|3)\s*,/.test(window.getComputedStyle(el).backgroundColor||''))el.classList.add('lm-btn-soft');}
        if(/Vista Previa en Vivo/i.test(txt)&&el.offsetHeight<45&&el.nextElementSibling)el.nextElementSibling.classList.add('lm-clean-stage');
        if(/Playfair Display|Impact \+|Montserrat \+|Georgia \+/i.test(txt)&&el.offsetHeight>=55&&el.offsetHeight<=155&&el.offsetWidth<220)el.classList.add('lm-preset-card');
        if(txt.includes('Nueva')&&txt.includes('Combinaci')&&!txt.includes('Playfair')&&el.offsetHeight>45&&el.offsetHeight<140&&el.children.length<=4)el.classList.add('lm-nueva-comb');
        if((el.tagName==='H2'||el.classList.contains('section-title'))&&el.offsetWidth>300&&!/Escaner de Video/i.test(txt))el.classList.add('lm-section-heading');
        if((el.tagName==='H1'||el.tagName==='H3')&&!el.closest('[style*="linear-gradient"]'))el.classList.add('lm-text');
        if(el.tagName==='P'&&!el.closest('[style*="linear-gradient"]')&&!el.closest('.lm-subbox'))el.classList.add('lm-subtext');
      });
    }
    sync();
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
  setTimeout(init,250);
  document.addEventListener('keydown',e=>{if(e.key==='Escape')getAb().forEach(cerrar);});
})();
