document.documentElement.classList.add('js');
(function(){
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  // появление секций один раз
  var rvs = document.querySelectorAll('.rv');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function(es){ es.forEach(function(e){ if (e.isIntersecting){ e.target.classList.add('in'); io.unobserve(e.target);} }); }, {threshold:0.12});
    rvs.forEach(function(el){ io.observe(el); });
  } else { rvs.forEach(function(el){ el.classList.add('in'); }); }
  setTimeout(function(){ rvs.forEach(function(el){ el.classList.add('in'); }); }, 3000);

  // ползунок до / после
  var ba = document.querySelector('.ba');
  if (ba) {
    var range = ba.querySelector('.ba__range');
    var set = function(v){ ba.style.setProperty('--p', v + '%'); };
    range.addEventListener('input', function(){ set(range.value); });
    var drag = false;
    var fromX = function(x){ var r = ba.getBoundingClientRect(); var v = Math.max(0, Math.min(100, (x - r.left) / r.width * 100)); range.value = v; set(v); };
    ba.addEventListener('pointerdown', function(e){ drag = true; fromX(e.clientX); });
    window.addEventListener('pointermove', function(e){ if (drag) fromX(e.clientX); });
    window.addEventListener('pointerup', function(){ drag = false; });
    // лёгкий показ при первом появлении
    if (!reduce && 'IntersectionObserver' in window) {
      var seen = false;
      new IntersectionObserver(function(es, o){ if (es[0].isIntersecting && !seen) { seen = true; o.disconnect();
        var t0 = null; var anim = function(t){ if (!t0) t0 = t; var k = Math.min(1, (t - t0) / 1400); var v = 50 + Math.sin(k * Math.PI) * 22; if (!drag) { range.value = v; set(v); } if (k < 1) requestAnimationFrame(anim); else { range.value = 50; set(50); } };
        requestAnimationFrame(anim); } }, {threshold:0.4}).observe(ba);
    }
  }

  // закреплённая схема процесса: линия рисуется, этапы и состояния предмета меняются по прокрутке
  var proc = document.querySelector('.proc');
  if (proc) {
    var steps = proc.querySelectorAll('.step');
    var states = proc.querySelectorAll('.predmet__st');
    var stage = proc.querySelector('.proc__stage span');
    var tag = document.getElementById('predmet-tag');
    var tags = ['до', 'план работ', 'в работе', 'после'];
    var show = function(active, prog){
      proc.style.setProperty('--prog', prog);
      steps.forEach(function(s, i){ s.classList.toggle('on', i <= active); });
      proc.querySelectorAll('.proc__rail-dots i').forEach(function(d, i){ d.classList.toggle('on', i <= active); });
      states.forEach(function(s, i){ s.classList.toggle('on', i === active); });
      if (stage) stage.textContent = '0' + (active + 1);
      if (tag) tag.textContent = tags[active];
    };
    var tick = function(){
      if (window.innerWidth <= 800 || reduce) { show(3, 1); return; }
      var r = proc.getBoundingClientRect();
      var total = r.height - window.innerHeight;
      var p = Math.max(0, Math.min(1, -r.top / total));
      show(Math.min(3, Math.floor(p * 4)), p.toFixed(3));
    };
    window.addEventListener('scroll', tick, {passive:true});
    window.addEventListener('resize', tick);
    tick();
  }

  // «что реставрируем»: наведение, тап и клавиатура раскрывают предмет с фото и ценой
  var items = document.querySelectorAll('.wi');
  if (items.length) {
    var pic = document.getElementById('what-pic');
    var picImg = pic.querySelector('img');
    var pick = function(btn){
      items.forEach(function(b){ b.classList.toggle('on', b === btn); b.setAttribute('aria-selected', b === btn ? 'true' : 'false'); });
      pic.setAttribute('data-half', btn.getAttribute('data-half') || '');
      picImg.src = 'img/' + btn.getAttribute('data-img') + '.webp';
      picImg.alt = btn.getAttribute('data-cap');
      document.getElementById('what-cap').textContent = btn.getAttribute('data-cap');
      document.getElementById('what-price').textContent = btn.getAttribute('data-price');
      document.getElementById('what-time').textContent = btn.getAttribute('data-time');
    };
    items.forEach(function(btn){
      btn.addEventListener('mouseenter', function(){ pick(btn); });
      btn.addEventListener('focus', function(){ pick(btn); });
      btn.addEventListener('click', function(){ pick(btn); });
    });
  }

  // оживающие цифры
  var nums = document.querySelectorAll('.num[data-count]');
  if (!reduce && 'IntersectionObserver' in window) {
    nums.forEach(function(el){
      var target = parseInt(el.getAttribute('data-count'), 10);
      var prefix = el.textContent.indexOf('с ') === 0 ? 'с ' : '';
      var suffix = el.textContent.indexOf('месяц') > -1 ? ' месяцев' : '';
      new IntersectionObserver(function(es, o){ if (!es[0].isIntersecting) return; o.disconnect();
        var start = target > 100 ? target - 14 : 0; var t0 = null;
        var run = function(t){ if (!t0) t0 = t; var k = Math.min(1, (t - t0) / 1200); var v = Math.round(start + (target - start) * (1 - Math.pow(1 - k, 3))); el.textContent = prefix + v + suffix; if (k < 1) requestAnimationFrame(run); };
        requestAnimationFrame(run);
      }, {threshold:0.6}).observe(el);
    });
  }
})();

(function(){
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fmt = function(n){ return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ' '); };
  // калькулятор: предмет и состояние, цена «от» и срок с анимированной цифрой
  var calc = document.getElementById('calc');
  if (calc) {
    var priceEl = document.getElementById('calc-price');
    var priceBox = calc.querySelector('.calc__price');
    var current = 4500, raf = null;
    var animate = function(to){
      if (raf) cancelAnimationFrame(raf);
      if (reduce) { current = to; priceEl.textContent = fmt(to); return; }
      var from = current, t0 = null;
      priceBox.classList.add('tick');
      setTimeout(function(){ priceBox.classList.remove('tick');
        var run = function(t){ if (!t0) t0 = t; var k = Math.min(1, (t - t0) / 600); var v = Math.round(from + (to - from) * (1 - Math.pow(1 - k, 3))); priceEl.textContent = fmt(v); if (k < 1) raf = requestAnimationFrame(run); else current = to; };
        raf = requestAnimationFrame(run);
      }, 180);
    };
    var pickIn = function(btn){
      var group = btn.parentNode;
      group.querySelectorAll('.chip').forEach(function(c){ c.classList.toggle('on', c === btn); c.setAttribute('aria-checked', c === btn ? 'true' : 'false'); });
      var item = calc.querySelector('.chips [data-from].on');
      animate(parseInt(item.getAttribute('data-from'), 10));
      document.getElementById('calc-term').textContent = item.getAttribute('data-term');
      var cond = calc.querySelector('[data-cond].on');
      document.getElementById('calc-cond').textContent = cond.getAttribute('data-cond');
    };
    calc.querySelectorAll('.chip').forEach(function(b){ b.addEventListener('click', function(){ pickIn(b); }); });
    document.getElementById('calc-reup').addEventListener('change', function(e){ document.getElementById('calc-reup-note').hidden = !e.target.checked; });
  }
  // отзывы: переключение крупной цитаты и фото предмета
  var rqs = document.querySelectorAll('.rq');
  if (rqs.length) {
    var ri = 0;
    var photo = document.getElementById('rev-photo');
    var showRev = function(n){
      ri = (n + rqs.length) % rqs.length;
      rqs.forEach(function(q, i){ q.classList.toggle('on', i === ri); });
      var q = rqs[ri];
      var img = photo.querySelector('img');
      img.src = 'img/' + q.getAttribute('data-img') + '.webp';
      img.alt = q.getAttribute('data-cap');
      photo.setAttribute('data-half', q.getAttribute('data-half') || '');
      document.getElementById('rev-cap').textContent = q.getAttribute('data-cap');
      document.getElementById('rev-i').textContent = '0' + (ri + 1);
    };
    document.getElementById('rev-prev').addEventListener('click', function(){ showRev(ri - 1); });
    document.getElementById('rev-next').addEventListener('click', function(){ showRev(ri + 1); });
  }
  // аккордеон: открыт один вопрос, закрытие с анимацией
  var faq = document.querySelectorAll('.faq__list details');
  faq.forEach(function(d){
    d.querySelector('summary').addEventListener('click', function(e){
      e.preventDefault();
      if (d.open) { d.classList.add('closing'); setTimeout(function(){ d.open = false; d.classList.remove('closing'); }, reduce ? 0 : 380); return; }
      faq.forEach(function(o){ if (o !== d) o.open = false; });
      d.open = true;
    });
  });
  // курсорный акцент на компьютере
  if (window.matchMedia('(pointer: fine)').matches && !reduce) {
    var cur = document.createElement('div');
    cur.className = 'cursor'; cur.setAttribute('aria-hidden', 'true');
    document.body.appendChild(cur);
    var x = 0, y = 0, cx = 0, cy = 0;
    window.addEventListener('pointermove', function(e){ x = e.clientX; y = e.clientY; cur.classList.add('seen'); }, {passive:true});
    var loop = function(){ cx += (x - cx) * 0.18; cy += (y - cy) * 0.18; cur.style.transform = 'translate(' + cx + 'px,' + cy + 'px)'; requestAnimationFrame(loop); };
    loop();
    document.querySelectorAll('.what__pic,.predmet,.ba,.finale-scene__photo,.reviews__photo,.master__photo').forEach(function(el){
      el.addEventListener('pointerenter', function(){ cur.classList.add('big'); });
      el.addEventListener('pointerleave', function(){ cur.classList.remove('big'); });
    });
  }
})();
