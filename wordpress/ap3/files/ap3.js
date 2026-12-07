/* AP3 new design. Built by wordpress/ap3/build_ap3.py. */
(function(){
  /* Menu */
  var menu=document.querySelector('.ap3 .menu-btn'),nav=document.getElementById('ap3-nav');
  if(menu&&nav){
    var closeMenu=function(){menu.setAttribute('aria-expanded','false');nav.classList.remove('open')};
    menu.addEventListener('click',function(){var open=menu.getAttribute('aria-expanded')!=='true';menu.setAttribute('aria-expanded',open);nav.classList.toggle('open',open)});
    document.addEventListener('keydown',function(e){
      if(e.key!=='Escape')return;
      var o=nav.querySelector('li.open');
      if(o){o.classList.remove('open');o.querySelector('.sub-toggle').setAttribute('aria-expanded','false');o.querySelector('.sub-toggle').focus();return}
      if(nav.classList.contains('open')){closeMenu();menu.focus()}
    });
    nav.addEventListener('click',function(e){if(e.target.closest('a'))closeMenu()});
    [].forEach.call(nav.querySelectorAll('.sub-toggle'),function(b){
      b.addEventListener('click',function(){
        var li=b.parentNode,open=!li.classList.contains('open');
        [].forEach.call(nav.querySelectorAll('li.open'),function(x){if(x!==li){x.classList.remove('open');x.querySelector('.sub-toggle').setAttribute('aria-expanded','false')}});
        li.classList.toggle('open',open);b.setAttribute('aria-expanded',open);
      });
    });
    document.addEventListener('click',function(e){if(!e.target.closest('#ap3-nav li.has-sub')){[].forEach.call(nav.querySelectorAll('li.open'),function(x){x.classList.remove('open');x.querySelector('.sub-toggle').setAttribute('aria-expanded','false')})}});
    /* Current page */
    var here=location.pathname.replace(/\/?$/,'/');
    [].forEach.call(nav.querySelectorAll('a[href^="/"]'),function(a){
      if(a.getAttribute('href')===here){a.setAttribute('aria-current','page');var top=a.closest('.has-sub');if(top&&top.firstElementChild!==a)top.firstElementChild.setAttribute('aria-current','true')}
    });
  }
  /* Quote links go to the form on the home page */
  if(document.getElementById('quote')){[].forEach.call(document.querySelectorAll('a.ap3-quote'),function(a){a.setAttribute('href','#quote')})}

  /* Swipe rows on phones: focusable only while they scroll sideways (keyboard users can then scroll them) */
  var rows=document.querySelectorAll('.ap3 .cards,.ap3 .steps,.ap3 .towns,.ap3 .reviews');
  var syncRows=function(){[].forEach.call(rows,function(r){if(r.scrollWidth>r.clientWidth+4){r.setAttribute('tabindex','0')}else{r.removeAttribute('tabindex')}})};
  syncRows();window.addEventListener('resize',syncRows);

  /* Ticker pause */
  var tk=document.querySelector('.ap3 .ticker'),tb=tk&&tk.querySelector('.ticker-btn');
  if(tb){tb.addEventListener('click',function(){var p=!tk.classList.contains('is-paused');tk.classList.toggle('is-paused',p);tb.setAttribute('aria-pressed',p);tb.setAttribute('aria-label',p?'Play scrolling reviews':'Pause scrolling reviews')})}

  if(document.getElementById('scrub')){
  /* Before/after scrubber: sweeps once when it scrolls into view */
  var scrub=document.getElementById('scrub'),range=document.getElementById('scrub-range'),clock=document.getElementById('clock');
  var START=8*60+31,END=13*60+9,touched=false,played=false;
  function two(n){return(n<10?'0':'')+n}
  function set(v){
    v=Math.max(0,Math.min(100,v));
    scrub.style.setProperty('--pos',(100-v)+'%');
    var m=Math.round(START+(END-START)*v/100),t=two(Math.floor(m/60))+':'+two(m%60);
    clock.textContent=t;
    range.setAttribute('aria-valuetext',t+(v<50?', mostly before':', mostly after'));
  }
  /* Before on the left, after on the right: the knob position is 100 minus the progress through the day. */
  range.addEventListener('input',function(){touched=true;set(100-range.value)});
  range.addEventListener('pointerdown',function(){touched=true});
  set(0);
  var reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function sweep(){
    if(played)return;played=true;
    if(reduce){range.value=45;set(55);return}
    var t0=null,dur=2000;
    function step(ts){
      if(touched)return;
      if(!t0)t0=ts;
      var p=Math.min(1,(ts-t0)/dur),v=Math.round(55*(1-Math.pow(1-p,3)));
      range.value=100-v;set(v);
      if(p<1)requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  if('IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){setTimeout(sweep,300);io.disconnect()}})},{threshold:.5});
    io.observe(scrub);
  }else{sweep()}

    }

  if(document.getElementById('area-check')){
  /* Area checker */
  var AREAS={
    'Bedfordshire':['Bedford','Luton','Dunstable','Leighton Buzzard','Ampthill','Arlesey','Barton-le-Clay','Biggleswade','Caddington','Cople','Cranfield','Eaton Bray','Flitwick','Harlington','Houghton Regis','Husborne Crawley','Kempston','Lidlington','Linslade','Potton'],
    'Hertfordshire':['Berkhamsted','Tring','Hemel Hempstead','Watford','St Albans','Harpenden','Stevenage','Hitchin','Letchworth Garden City','Welwyn Garden City','Abbots Langley','Ashwell','Baldock','Barnet','Borehamwood','Buntingford','Bushey','Chorleywood','Cuffley','Elstree','Hatfield','Hertford','Hertingfordbury'],
    'Buckinghamshire':['Aylesbury','Milton Keynes','Buckingham','Wendover','Amersham','Aston Clinton','Beaconsfield','Bierton','Bletchley','Bourne End','Chalfont St Giles','Chalfont St Peter','Chesham','Farnham Royal','Gerrards Cross','Great Missenden','Haddenham','Hazlemere','High Wycombe']
  };
  var index={},dl=document.getElementById('town-list');
  function norm(x){return x.toLowerCase().replace(/\bsaint\b/g,'st').replace(/[^a-z]/g,'')}
  Object.keys(AREAS).forEach(function(c){AREAS[c].forEach(function(t){index[norm(t)]={town:t,county:c};var o=document.createElement('option');o.value=t;dl.appendChild(o)})});
  var out=document.getElementById('area-result'),townIn=document.getElementById('town');
  document.getElementById('area-check').addEventListener('submit',function(e){
    e.preventDefault();
    var q=townIn.value.trim(),hit=index[norm(q)];
    out.className='area-result';out.textContent='';
    if(!q){out.textContent='Type a town or village, then press Check.';townIn.focus();return}
    var b=document.createElement('b');
    if(hit){
      out.classList.add('yes');
      b.textContent=hit.town==='Leighton Buzzard'?'Yes, that’s where we’re based!':'Yes, we cover '+hit.town+', '+hit.county+'.';
      out.appendChild(b);out.appendChild(document.createTextNode(' '));
      var a=document.createElement('a');a.href='#quote';a.textContent='Get a free quote';out.appendChild(a);
    }else{
      b.textContent=q+' isn’t on our list yet.';
      out.appendChild(b);out.appendChild(document.createTextNode(' We may still reach you. Send your postcode and we’ll confirm.'));
    }
  });

    }
})();
