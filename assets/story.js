/* Enhance the reading page without making the story depend on JavaScript. */
(() => {
  'use strict';
  const reader = document.querySelector('[data-story-reader]');
  if (!reader) return;
  reader.classList.add('has-story-effects');
  const toolbar = reader.querySelector('.story-toolbar');
  const manuscript = reader.querySelector('.story-manuscript');
  const chapters = [...reader.querySelectorAll('.story-chapter')];
  const chapterLinks = [...reader.querySelectorAll('[data-story-chapter-link]')];
  const contents = reader.querySelector('.story-contents');
  const compact = window.matchMedia('(max-width: 800px)');
  const progress = reader.querySelector('.story-progress');
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const snow = reader.querySelector('.story-snow');
  const snowToggle = reader.querySelector('[data-story-snow-toggle]');
  let snowEnabled = !reducedMotion.matches;
  let queued = false;
  const initialChapter = chapters.find(chapter => chapter.id === location.hash.slice(1));
  let readerInteracted = false;

  function resizeToolbar() {
    const height = `${Math.ceil(toolbar.getBoundingClientRect().height)}px`;
    reader.style.setProperty('--story-toolbar-height', height);
    document.documentElement.style.setProperty('--story-toolbar-height', height);
    scheduleUpdate();
  }
  function fitContents() {
    contents.open = !compact.matches;
    scheduleUpdate();
  }
  function updateReading() {
    queued = false;
    const offset = toolbar.getBoundingClientRect().bottom + 28;
    let active = chapters[0];
    for (const chapter of chapters) {
      if (chapter.getBoundingClientRect().top <= offset) active = chapter;
    }
    chapterLinks.forEach(link => {
      if (link.dataset.storyChapterLink === active.id) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
    const bounds = manuscript.getBoundingClientRect();
    const total = Math.max(1, bounds.height - (innerHeight - offset));
    const fraction = Math.max(0, Math.min(1, (offset - bounds.top) / total));
    progress.style.setProperty('--story-progress', String(fraction));
    progress.setAttribute('aria-valuenow', String(Math.round(fraction * 100)));
  }
  function scheduleUpdate() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(updateReading);
  }
  function renderSnow() {
    snow.hidden = reducedMotion.matches || !snowEnabled;
    snowToggle.hidden = reducedMotion.matches;
    snowToggle.setAttribute('aria-pressed', String(!snow.hidden));
    snowToggle.textContent = snow.hidden ? snowToggle.dataset.labelOff : snowToggle.dataset.labelOn;
  }
  snowToggle.addEventListener('click', () => {
    snowEnabled = !snowEnabled;
    renderSnow();
  });
  reducedMotion.addEventListener('change', () => {
    snowEnabled = !reducedMotion.matches;
    renderSnow();
  });
  const printButton = reader.querySelector('[data-story-print]');
  printButton.hidden = false;
  printButton.addEventListener('click', () => window.print());
  chapterLinks.forEach(link => link.addEventListener('click', () => {
    if (compact.matches) contents.open = false;
  }));
  // Keep the current chapter when the reader switches between the two editions.
  reader.querySelectorAll('.story-language a').forEach(link => link.addEventListener('click', () => {
    const chapter = chapterLinks.find(item => item.hasAttribute('aria-current'));
    if (chapter) {
      const target = new URL(link.href);
      target.hash = chapter.dataset.storyChapterLink;
      link.href = target.href;
    }
  }));
  // Align a chapter link after fonts and illustrations establish the final layout.
  function alignInitialChapter() {
    if (!initialChapter) return;
    document.fonts.ready.then(() => requestAnimationFrame(() => {
      resizeToolbar();
      requestAnimationFrame(() => {
        if (!readerInteracted) initialChapter.scrollIntoView({block: 'start', behavior: 'instant'});
      });
    }));
  }
  for (const event of ['pointerdown', 'keydown', 'wheel', 'touchstart']) {
    addEventListener(event, () => { readerInteracted = true; }, {once: true, passive: true});
  }
  if ('ResizeObserver' in window) {
    const observer = new ResizeObserver(resizeToolbar);
    observer.observe(toolbar);
    observer.observe(manuscript);
  }
  addEventListener('scroll', scheduleUpdate, {passive: true});
  addEventListener('resize', resizeToolbar);
  addEventListener('load', resizeToolbar);
  if (document.readyState === 'complete') alignInitialChapter();
  else addEventListener('load', alignInitialChapter, {once: true});
  addEventListener('hashchange', scheduleUpdate);
  compact.addEventListener('change', fitContents);
  renderSnow();
  fitContents();
  resizeToolbar();
})();
