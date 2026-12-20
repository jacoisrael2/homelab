// Tema claro/escuro compartilhado pelas páginas. Carregado no <head> para não piscar.
(() => {
  const root = document.documentElement;
  let saved = null;
  try { saved = localStorage.getItem('theme'); } catch (e) {}
  if (saved === 'light' || saved === 'dark') root.dataset.theme = saved;
  const current = () => root.dataset.theme || (matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark');
  const sync = () => document.querySelectorAll('.theme').forEach(b => {
    const dark = current() === 'dark';
    b.setAttribute('aria-pressed', String(!dark));
    b.setAttribute('aria-label', dark ? 'Tema claro · Light theme' : 'Tema escuro · Dark theme');
  });
  addEventListener('DOMContentLoaded', () => {
    sync();
    document.querySelectorAll('.theme').forEach(b => b.addEventListener('click', () => {
      const next = current() === 'dark' ? 'light' : 'dark';
      root.dataset.theme = next;
      try { localStorage.setItem('theme', next); } catch (e) {}
      sync();
    }));
  });
})();
