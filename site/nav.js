// 顶栏“产品”悬浮菜单：鼠标移上去展开、移开稍等一下收起；键盘 Tab 进来也会展开，Esc 收起喵～
(() => {
  document.querySelectorAll('.has-menu').forEach((m) => {
    const t = m.querySelector('.menu-trigger');
    let timer;
    const set = (open) => { clearTimeout(timer); m.classList.toggle('open', open); t.setAttribute('aria-expanded', open); };
    m.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') set(true); });
    m.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') { clearTimeout(timer); timer = setTimeout(() => set(false), 140); } });
    m.addEventListener('focusin', () => set(true));
    m.addEventListener('focusout', (e) => { if (!m.contains(e.relatedTarget)) set(false); });
    addEventListener('keydown', (e) => { if (e.key === 'Escape' && m.classList.contains('open')) { set(false); t.focus(); } });
  });
})();
