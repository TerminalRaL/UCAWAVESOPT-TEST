(function(){
  var KEY='ucawaves-course-progress-v1';
  function load(){try{return JSON.parse(localStorage.getItem(KEY)||'[]')}catch(e){return []}}
  function save(list){try{localStorage.setItem(KEY,JSON.stringify(list))}catch(e){}}
  var done=load();
  var total=document.querySelectorAll('.rail li[data-slug]').length;
  function paint(){
    document.querySelectorAll('[data-slug]').forEach(function(el){
      el.classList.toggle('done',done.indexOf(el.getAttribute('data-slug'))>-1);
    });
    var m=document.querySelector('.meter span'),t=document.querySelector('.meter-text');
    if(m&&total){m.style.width=Math.round(done.length/total*100)+'%'}
    if(t&&total){t.textContent=done.length+' of '+total+' sections marked complete'}
    var b=document.getElementById('markdone');
    if(b){var on=done.indexOf(b.getAttribute('data-slug'))>-1;b.setAttribute('aria-pressed',on);b.textContent=on?'Marked complete':'Mark this section complete'}
  }
  paint();
  var b=document.getElementById('markdone');
  if(b){b.addEventListener('click',function(){
    var s=b.getAttribute('data-slug'),i=done.indexOf(s);
    if(i>-1){done.splice(i,1)}else{done.push(s)}
    save(done);paint();
  })}
  var p=document.getElementById('printbtn');
  if(p){p.addEventListener('click',function(){
    document.querySelectorAll('details.slides').forEach(function(d){d.open=true});window.print();
  })}
  var tg=document.querySelector('.railtoggle'),rail=document.getElementById('rail');
  if(tg&&rail){tg.addEventListener('click',function(){
    var o=rail.classList.toggle('open');tg.setAttribute('aria-expanded',o);
  })}
  if(location.hash){var h=document.getElementById(location.hash.slice(1));if(h&&h.tagName==='DETAILS'){h.open=true}}
})();
