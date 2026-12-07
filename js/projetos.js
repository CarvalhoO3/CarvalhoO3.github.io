// Lê projetos.json e monta a lista. Projetos com "em_breve": true ficam escondidos.
const lista = document.querySelector('.lista-projetos');
const filtros = document.querySelector('.filtros');
const status = document.querySelector('.aviso[role="status"]');

function el(tag, classe, texto) {
  const n = document.createElement(tag);
  if (classe) n.className = classe;
  if (texto) n.textContent = texto;
  return n;
}

function linkGithub() {
  const a = el('a', '', 'GitHub');
  a.href = 'https://github.com/CarvalhoO3';
  return a;
}

function cartao(p) {
  const art = el('article', 'projeto');
  art.dataset.categoria = p.categoria || '';
  if (p.categoria) art.append(el('p', 'projeto-tipo', p.categoria));
  art.append(el('h3', '', p.titulo));
  if (p.frase) art.append(el('p', 'projeto-frase', p.frase));

  if (p.destaques && p.destaques.length) {
    const ul = el('ul', 'destaques');
    for (const d of p.destaques) {
      const li = el('li');
      li.append(el('span', 'destaque-numero', d.numero), el('span', 'destaque-texto', d.texto));
      ul.append(li);
    }
    art.append(ul);
  }

  if (p.tecnologias && p.tecnologias.length) {
    const ul = el('ul', 'tecnologias');
    ul.setAttribute('aria-label', 'Tecnologias');
    for (const t of p.tecnologias) ul.append(el('li', '', t));
    art.append(ul);
  }

  const links = el('div', 'projeto-links');
  if (p.github) {
    const a = el('a', 'botao botao-principal', 'Ver no GitHub');
    a.href = p.github;
    links.append(a);
  }
  if (p.painel) {
    const a = el('a', 'botao', 'Abrir painel');
    a.href = p.painel;
    links.append(a);
  }
  if (links.childElementCount) art.append(links);
  return art;
}

function montarFiltros(projetos, cartoes) {
  const categorias = [...new Set(projetos.map((p) => p.categoria).filter(Boolean))];
  if (categorias.length < 2) return;
  const botoes = [];
  const escolher = (cat, botao) => {
    for (const b of botoes) b.setAttribute('aria-pressed', String(b === botao));
    for (const c of cartoes) c.hidden = cat !== null && c.dataset.categoria !== cat;
  };
  for (const cat of [null, ...categorias]) {
    const b = el('button', 'filtro', cat || 'Todos');
    b.type = 'button';
    b.setAttribute('aria-pressed', String(cat === null));
    b.addEventListener('click', () => escolher(cat, b));
    botoes.push(b);
    filtros.append(b);
  }
  filtros.hidden = false;
}

async function carregar() {
  try {
    const resp = await fetch('projetos.json', { cache: 'no-cache' });
    if (!resp.ok) throw new Error(resp.status);
    const { projetos } = await resp.json();
    const prontos = projetos.filter((p) => !p.em_breve && p.titulo);
    lista.replaceChildren();
    if (!prontos.length) {
      status.textContent = 'Os projetos estão sendo publicados. Enquanto isso, veja o ';
      status.append(linkGithub(), '.');
      return;
    }
    status.textContent = '';
    status.hidden = true;
    const cartoes = prontos.map(cartao);
    lista.append(...cartoes);
    montarFiltros(prontos, cartoes);
  } catch {
    lista.replaceChildren();
    status.textContent = 'Não deu para carregar a lista de projetos. Todos estão no ';
    status.append(linkGithub(), '.');
  }
}

carregar();
