(function(){
  var chips=document.querySelectorAll('.chip'), rows=document.querySelectorAll('.rfi tbody tr');
  chips.forEach(function(c){c.addEventListener('click',function(){
    chips.forEach(function(x){x.classList.toggle('on',x===c)});
    var f=c.getAttribute('data-f');
    rows.forEach(function(r){r.hidden=(f!=='all'&&r.getAttribute('data-s')!==f)});
  })});
  document.addEventListener('click',function(e){
    var b=e.target.closest&&e.target.closest('.copy'); if(!b)return;
    var t=b.parentNode.querySelector('code').textContent;
    var ok=function(){var o=b.textContent;b.textContent='Copiado';setTimeout(function(){b.textContent=o},1400)};
    var fail=function(){var r=document.createRange();r.selectNodeContents(b.parentNode.querySelector('code'));var s=window.getSelection();s.removeAllRanges();s.addRange(r);b.textContent='Selecionado'};
    try{navigator.clipboard.writeText(t).then(ok,fail)}catch(err){fail()}
  });
  // abrir linha do RFI vinda de link com filtro ativo
  window.addEventListener('hashchange',function(){var m=location.hash.match(/^#r\d+$/);if(m){var r=document.querySelector(m[0]);if(r&&r.hidden){document.querySelector('.chip[data-f="all"]').click()}}});
})();
