(() => {
  'use strict';
  const links = [...document.querySelectorAll('[data-tg-role]')];
  const roles = links.map(link => document.getElementById(link.hash.slice(1)));
  const clips = [...document.querySelectorAll('.tg audio')];
  function choose(target, focus = false) {
    roles.forEach((panel, i) => {
      if (panel !== target) {
        panel.querySelector('audio').pause();
        panel.hidden = true;
        links[i].removeAttribute('aria-current');
      } else {
        panel.hidden = false;
        links[i].setAttribute('aria-current', 'true');
      }
    });
    if (focus) target.querySelector('h3').focus({preventScroll:true});
  }
  const byHash = () => roles.find(panel => `#${panel.id}` === location.hash);
  links.forEach((link, i) => link.addEventListener('click', event => {
    if (event.ctrlKey || event.shiftKey || event.altKey || event.metaKey) return;
    event.preventDefault();
    if (location.hash !== link.hash) history.pushState(null, '', link.hash);
    choose(roles[i], true);
  }));
  addEventListener('popstate', () => {
    const target = byHash();
    if (target || !location.hash) choose(target || roles[0]);
  });
  addEventListener('hashchange', () => { const target = byHash(); if (target) choose(target); });
  const first = byHash();
  choose(first || roles[0]);
  if (first) requestAnimationFrame(() => first.scrollIntoView({behavior:'instant'}));
  clips.forEach(clip => clip.addEventListener('play', () => {
    clips.forEach(other => { if (clip !== other) other.pause(); });
  }));
  const print = document.getElementById('tg-print');
  print.hidden = false;
  print.addEventListener('click', () => window.print());
})();
