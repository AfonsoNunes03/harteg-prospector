# Camada de edição visual

Para gerar `editor.html`: copia o `index.html` do cliente e injeta o bloco abaixo imediatamente antes de `</body>`. Não alteres mais nada na página.

**Nota (Fase 2):** este ficheiro é copiado literalmente pelo LLM para dentro de cada `[slug]-editor.html` gerado — editar este documento só afeta gerações futuras (`/criar-site`, `/redesenhar`, `/editor`), nunca ficheiros já gerados antes desta alteração. Para um cliente antigo ganhar o controlo de pré-visualização, é preciso voltar a correr `/editor [cliente]`.

Como funciona para o utilizador:
- Clicar em qualquer texto → edita diretamente na página (contenteditable).
- Clicar em qualquer imagem → seletor de ficheiro; a imagem escolhida é incorporada em base64.
- Barra fixa no topo com "Exportar página" → transfere o HTML limpo (sem a camada de edição), pronto para substituir o `index.html` e publicar.
- Barra fixa no topo com Desktop/Tablet/Mobile → só muda a LARGURA da pré-visualização (nunca o conteúdo). Útil para validar responsividade sem sair do editor — ver skill `dashboard-leads` para o checklist completo de validação responsiva manual.

```html
<!-- PROSPECTOR-EDITOR-START -->
<style id="pe-style">
#pe-bar{position:fixed;top:0;left:0;right:0;z-index:99999;background:#111;color:#fff;font:14px/1 -apple-system,Segoe UI,Roboto,sans-serif;display:flex;align-items:center;gap:16px;padding:10px 16px;box-shadow:0 2px 8px rgba(0,0,0,.3)}
#pe-bar button{background:#22c55e;color:#fff;border:0;border-radius:8px;padding:8px 16px;font-weight:600;cursor:pointer}
#pe-bar button:hover{background:#16a34a}
#pe-bar .pe-dev{background:#333;padding:6px 12px;font-weight:600}
#pe-bar .pe-dev.on{background:#3b82f6}
body{margin-top:44px !important}
#pe-viewport{margin:0 auto;max-width:100%;transition:max-width .15s ease}
.pe-hover{outline:2px dashed #22c55e !important;outline-offset:2px;cursor:pointer}
[contenteditable="true"]:focus{outline:2px solid #3b82f6 !important;outline-offset:2px}
</style>
<div id="pe-bar">
  <strong>Modo edição</strong>
  <span>Clica em textos para editar · clica em imagens para trocar</span>
  <button class="pe-dev on" id="pe-dev-desktop" type="button">Desktop</button>
  <button class="pe-dev" id="pe-dev-tablet" type="button">Tablet</button>
  <button class="pe-dev" id="pe-dev-mobile" type="button">Mobile</button>
  <button id="pe-export" type="button">Exportar página</button>
</div>
<input type="file" id="pe-file" accept="image/*" style="display:none">
<script id="pe-script">
(function(){
  // Controlo de largura (Fase 2) — embrulha todo o conteúdo existente do <body>
  // (exceto a própria barra/estilo/ficheiro/script do editor) num contentor
  // redimensionável. Só altera a LARGURA de pré-visualização, nunca o conteúdo —
  // por isso corre ANTES de ligar os listeners de texto/imagem: querySelectorAll
  // continua a encontrar todos os elementos independentemente da profundidade de
  // aninhamento, e #pe-bar continua fora do wrapper (position:fixed não é afetado
  // por um ancestral sem transform/filter/contain).
  var vp=document.createElement('div');vp.id='pe-viewport';
  Array.prototype.slice.call(document.body.childNodes).forEach(function(n){
    if(n.id==='pe-bar'||n.id==='pe-style'||n.id==='pe-file'||n.id==='pe-script')return;
    vp.appendChild(n);
  });
  document.body.appendChild(vp);
  function setDev(px,btn){
    vp.style.maxWidth=px||'100%';
    document.querySelectorAll('.pe-dev').forEach(function(b){b.classList.remove('on')});
    btn.classList.add('on');
  }
  document.getElementById('pe-dev-desktop').addEventListener('click',function(){setDev('',this)});
  document.getElementById('pe-dev-tablet').addEventListener('click',function(){setDev('768px',this)});
  document.getElementById('pe-dev-mobile').addEventListener('click',function(){setDev('390px',this)});

  var TEXT='h1,h2,h3,h4,h5,h6,p,li,a,span,button,td,th,figcaption,blockquote,strong,em';
  document.querySelectorAll(TEXT).forEach(function(el){
    if(el.closest('#pe-bar'))return;
    if(el.children.length===0||el.childElementCount<=1){
      el.addEventListener('click',function(e){
        if(el.tagName==='A'||el.tagName==='BUTTON')e.preventDefault();
        el.setAttribute('contenteditable','true');el.focus();
      });
      el.addEventListener('mouseenter',function(){el.classList.add('pe-hover')});
      el.addEventListener('mouseleave',function(){el.classList.remove('pe-hover')});
      el.addEventListener('blur',function(){el.removeAttribute('contenteditable')});
    }
  });
  var fileInput=document.getElementById('pe-file'),currentImg=null;
  document.querySelectorAll('img').forEach(function(img){
    img.addEventListener('click',function(e){e.preventDefault();e.stopPropagation();currentImg=img;fileInput.click()});
    img.addEventListener('mouseenter',function(){img.classList.add('pe-hover')});
    img.addEventListener('mouseleave',function(){img.classList.remove('pe-hover')});
  });
  fileInput.addEventListener('change',function(){
    var f=fileInput.files[0];if(!f||!currentImg)return;
    var r=new FileReader();
    r.onload=function(){currentImg.src=r.result;if(currentImg.srcset)currentImg.removeAttribute('srcset')};
    r.readAsDataURL(f);fileInput.value='';
  });
  document.getElementById('pe-export').addEventListener('click',function(){
    var doc=document.documentElement.cloneNode(true);
    // Desembrulha #pe-viewport NO CLONE (nunca na página viva — corromperia a
    // edição em curso) antes de remover os nós do editor, para o ficheiro
    // exportado não carregar nenhum vestígio do wrapper de pré-visualização.
    var vpClone=doc.querySelector('#pe-viewport');
    if(vpClone){while(vpClone.firstChild)vpClone.parentNode.insertBefore(vpClone.firstChild,vpClone);vpClone.parentNode.removeChild(vpClone)}
    ['#pe-bar','#pe-style','#pe-script','#pe-file'].forEach(function(s){var n=doc.querySelector(s);if(n)n.remove()});
    doc.querySelectorAll('[contenteditable]').forEach(function(n){n.removeAttribute('contenteditable')});
    doc.querySelectorAll('.pe-hover').forEach(function(n){n.classList.remove('pe-hover')});
    var html='<!DOCTYPE html>\n'+doc.outerHTML;
    var blob=new Blob([html],{type:'text/html'});
    var a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='index.html';a.click();
  });
})();
</script>
<!-- PROSPECTOR-EDITOR-END -->
```

Notas:
- Imagens trocadas ficam em base64 dentro do ficheiro — o HTML exportado cresce, mas continua autónomo e publicável.
- O comentário `PROSPECTOR-EDITOR-START/END` permite localizar e remover o bloco programaticamente se necessário.
- O `#pe-viewport` só existe durante a edição — o "Exportar página" desembrulha-o sempre no clone antes de gerar o ficheiro final, por isso o HTML publicado nunca tem essa `<div>` extra.
