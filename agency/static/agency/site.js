const motion = matchMedia('(prefers-reduced-motion: no-preference)');
const mouse = matchMedia('(hover: hover) and (pointer: fine)');
const stage = document.querySelector('.stage');
const cursor = document.querySelector('.cursor');

if ('IntersectionObserver' in window && motion.matches) {
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.isIntersecting) {
        entry.target.classList.remove('pending');
        observer.unobserve(entry.target);
      }
    }
  }, {rootMargin: '60px'});
  document.querySelectorAll('.reveal').forEach(section => {
    section.classList.add('pending');
    observer.observe(section);
  });
}

const header = document.querySelector('header');
const toggle = document.querySelector('.toggle');
const menu = document.querySelector('#main-menu');
const dialog = document.querySelector('#contact-dialog');
const slot = document.querySelector('#form-slot');
const form = slot.querySelector('form');
const hero = document.querySelector('.hero');
const links = [...menu.querySelectorAll('a:not([data-contact])')];
const mobile = matchMedia('(max-width: 940px)');

function setMenu(open) {
  toggle.setAttribute('aria-expanded', String(open));
}
toggle.addEventListener('click', () => setMenu(toggle.getAttribute('aria-expanded') !== 'true'));
document.addEventListener('click', event => {
  if (!header.contains(event.target) || event.target.closest('a')) setMenu(false);
});
document.addEventListener('focusin', event => {
  if (!header.contains(event.target)) setMenu(false);
});
mobile.addEventListener('change', () => setMenu(false));
document.documentElement.classList.add('enhanced');

// Move the same form between the page and dialog so typed answers survive either path.
let returnTo, suggestion = '';
const details = form.elements.namedItem('details');
for (const link of document.querySelectorAll('[data-contact]')) {
  link.addEventListener('click', event => {
    const {service, template} = link.dataset;
    if ((service || template) && (!details.value || details.value === suggestion)) {
      suggestion = template ? 'I like the ' + template + ' design. ' : 'I’m interested in ' + service + '. ';
      details.value = suggestion;
    }
    if (typeof dialog.showModal !== 'function') return;
    event.preventDefault();
    returnTo = mobile.matches && header.contains(link) ? toggle : link;
    hideCursor();
    dialog.append(form);
    dialog.showModal();
    dialog.scrollTop = 0;
    form.elements.namedItem('name').focus({preventScroll: true});
  });
}
dialog.querySelector('.close').addEventListener('click', () => dialog.close());
dialog.addEventListener('click', event => {
  if (event.target === dialog) dialog.close();
});
dialog.addEventListener('close', () => {
  slot.append(form);
  returnTo?.focus({preventScroll: true});
});
const phone = form.elements.namedItem('phone');
phone.addEventListener('input', () => {
  const length = phone.value.replace(/\D/g, '').length;
  phone.setCustomValidity(phone.value && (length < 7 || length > 15) ? 'Enter 7 to 15 digits.' : '');
});

let queued = false;
function updateScroll() {
  queued = false;
  header.classList.toggle('scrolled', scrollY > 8);
  const top = stage.getBoundingClientRect().top;
  if (motion.matches) {
    const progress = Math.max(0, Math.min(1, top / innerHeight));
    const distance = Math.min(1, scrollY / Math.max(stage.offsetTop - header.offsetHeight, 300));
    hero.style.setProperty('--rise', -distance * 80 + 'px');
    hero.style.setProperty('--opacity', 1 - distance ** 3);
    stage.style.setProperty('--tilt', progress * 9 + 'deg');
    stage.style.setProperty('--lift', (progress - .5) * stage.offsetHeight * .12 + 'px');
  } else {
    hero.removeAttribute('style');
    stage.removeAttribute('style');
  }
  const active = links.filter(link =>
    document.querySelector(link.hash).getBoundingClientRect().top <= header.offsetHeight + 50
  ).pop();
  for (const link of links) {
    if (link === active) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  }
}
function queueUpdate() {
  if (!queued) requestAnimationFrame(updateScroll);
  queued = true;
}
window.addEventListener('scroll', queueUpdate, {passive: true});
window.addEventListener('resize', queueUpdate);
motion.addEventListener('change', queueUpdate);
updateScroll();

function hideCursor() {
  document.body.classList.remove('tracking');
  cursor.classList.remove('pressed');
}
document.addEventListener('pointermove', event => {
  if (!motion.matches || !mouse.matches || event.pointerType !== 'mouse' || dialog.open ||
      navigator.maxTouchPoints || event.target.closest('input,textarea,select')) return hideCursor();
  const {clientX: targetX, clientY: targetY} = event;
  cursor.style.transform = 'translate3d(' + targetX + 'px,' + targetY + 'px,0)';
  cursor.classList.toggle('hot', Boolean(event.target.closest('a,button,summary,label')));
  document.body.classList.add('tracking');
  if (hero.contains(event.target)) {
    const ratio = targetX / innerWidth - .5;
    hero.style.setProperty('--light', 50 + ratio * 35 + '%');
    stage.style.setProperty('--yaw', ratio * 5 + 'deg');
  }
});
hero.addEventListener('pointerleave', () => {
  hero.style.removeProperty('--light');
  stage.style.removeProperty('--yaw');
});
document.addEventListener('pointerdown', () => cursor.classList.add('pressed'));
document.addEventListener('pointerup', () => cursor.classList.remove('pressed'));
document.documentElement.addEventListener('pointerleave', hideCursor);
window.addEventListener('blur', hideCursor);
document.addEventListener('keydown', event => {
  hideCursor();
  if (event.key !== 'Escape' || dialog.open) return;
  if (toggle.getAttribute('aria-expanded') === 'true') {
    setMenu(false);
    toggle.focus();
  } else if (document.querySelector('.info:target')) location.hash = 'footer';
});
document.querySelectorAll('.art img').forEach(img => {
  img.addEventListener('error', () => img.remove());
  if (img.complete && !img.naturalWidth) img.remove();
});

// Keep native scrolling. Derive the visible service from the distance through the band.
function setupProjects(section) {
  const frame = section.querySelector('.story-frame');
  const panels = [...section.querySelectorAll('.story')];
  const buttons = [...section.querySelectorAll('.steps button')];
  if (panels.length < 2 || !('inert' in HTMLElement.prototype)) return;
  let active = -1, inset, step, pending = false;

  function show(index) {
    if (index === active) return;
    const transferFocus = panels[active]?.contains(document.activeElement);
    active = index;
    panels.forEach((panel, i) => {
      panel.inert = i !== active;
      if (i === active) panel.removeAttribute('aria-hidden');
      if (i !== active) panel.setAttribute('aria-hidden', 'true');
      panel.classList.toggle('past', i < active);
      if (i === active) buttons[i].setAttribute('aria-current', 'step');
      else buttons[i].removeAttribute('aria-current');
    });
    if (transferFocus) buttons[active].focus({preventScroll: true});
  }

  function sync() {
    pending = false;
    if (!step) return;
    const distance = inset - section.getBoundingClientRect().top;
    show(Math.max(0, Math.min(panels.length - 1, Math.round(distance / step))));
  }

  function measure() {
    inset = header.offsetHeight;
    const height = innerHeight - inset;
    const enable = motion.matches && height > 420;
    section.classList.toggle('pinned', enable);
    section.style.setProperty('--inset', inset + 'px');
    section.style.setProperty('--frame', height + 'px');
    if (!enable || frame.offsetHeight > height) {
      section.classList.remove('pinned');
      step = 0;
      active = -1;
      panels.forEach(panel => {
        panel.inert = false;
        panel.removeAttribute('aria-hidden');
        panel.classList.remove('past');
      });
      return;
    }
    step = Math.round(height * .72);
    section.style.setProperty('--travel', step * (panels.length - 1) + 'px');
    sync();
  }

  buttons.forEach((button, i) => button.addEventListener('click', () => {
    const start = scrollY + section.getBoundingClientRect().top - inset;
    window.scrollTo({top: start + i * step, behavior: 'smooth'});
  }));
  window.addEventListener('scroll', () => {
    if (!pending && step) {
      pending = true;
      requestAnimationFrame(sync);
    }
  }, {passive: true});
  window.addEventListener('resize', measure);
  motion.addEventListener('change', measure);
  measure();
}
setupProjects(document.querySelector('#projects'));
