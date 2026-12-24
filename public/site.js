const names=[...document.querySelectorAll('.tabs a')].map(a=>a.dataset.pick);
const io=new IntersectionObserver(es=>es.forEach(x=>{if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target)}}),{rootMargin:'0px 0px -12% 0px'});
document.querySelectorAll('.msg').forEach(m=>io.observe(m));
function show(){
  const h=location.hash.slice(1),r=names.includes(h)?h:names[0];
  document.querySelectorAll('.for').forEach(d=>d.classList.toggle('on',d.dataset.for===r));
  document.querySelectorAll('[data-pick]').forEach(a=>a.dataset.pick===r?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current'));
}
// A tab keeps you where you are, to compare the same part; a card at the top takes you to the talk.
document.querySelectorAll('[data-pick]').forEach(a=>a.addEventListener('click',ev=>{
  ev.preventDefault();
  const near=[...document.querySelectorAll('main h2')].filter(h=>h.offsetParent&&h.getBoundingClientRect().top<innerHeight/2).pop();
  const box=near&&near.closest('.for'), blocks=r=>[...document.querySelectorAll(`.for[data-for=${r}]`)];
  const k=box?[...box.querySelectorAll('h2')].indexOf(near):-1, which=box?blocks(box.dataset.for).indexOf(box):-1;
  history.replaceState(null,'','#'+a.dataset.pick);show();
  if(!a.classList.contains('pick')&&near&&!box)return;
  const to=a.classList.contains('pick')||!box?document.getElementById('table'):blocks(a.dataset.pick)[which].querySelectorAll('h2')[k];
  (to.closest('section')||to).scrollIntoView();
}));
addEventListener('hashchange',show);show();
