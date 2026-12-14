// As linhas já vêm no HTML (geradas pelo projetos.py a partir do projetos.json).
// Aqui só entram a busca, os filtros por grupo e ferramenta e a contagem.
const area = document.querySelector('.filtros-area');
const itens = [...document.querySelectorAll('.lista-projetos .item')];
const contagem = document.querySelector('.contagem');
const grupos = [...document.querySelectorAll('.indice .grupo')];

// os grupos saem do próprio HTML, na ordem em que aparecem
const CATEGORIAS = [...new Set(itens.map((li) => li.dataset.categoria))];
const FERRAMENTAS = ['SQL', 'Python', 'Power BI', 'Automação'];

const normal = (t) => t.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

function el(tag, classe, texto) {
  const n = document.createElement(tag);
  if (classe) n.className = classe;
  if (texto) n.textContent = texto;
  return n;
}

if (area && itens.length > 1) {
  const total = itens.length;
  const dados = itens.map((li) => ({
    li,
    categoria: li.dataset.categoria,
    ferramentas: li.dataset.ferramentas ? li.dataset.ferramentas.split('|') : [],
    texto: normal(li.textContent),
  }));
  const estado = { busca: '', categoria: null, ferramenta: null };

  // Busca
  const busca = el('div', 'busca');
  const rotulo = el('label', '', 'Buscar projeto');
  rotulo.htmlFor = 'busca-projetos';
  const campo = el('input');
  campo.type = 'search';
  campo.id = 'busca-projetos';
  campo.placeholder = 'Ex.: Campinas, churn, Power BI';
  campo.autocomplete = 'off';
  busca.append(rotulo, campo);

  // Grupo de botões (um escolhido por vez; "Todos" limpa)
  function grupo(titulo, todos, opcoes, chave, contar) {
    const fs = el('fieldset', 'filtros');
    fs.append(el('legend', '', titulo));
    const botoes = [];
    for (const op of [null, ...opcoes]) {
      const n = op === null ? total : contar(op);
      if (op !== null && n === 0) continue;
      const b = el('button', 'filtro');
      b.type = 'button';
      b.dataset.valor = op ?? '';
      b.append(el('span', '', op ?? todos), el('span', 'so-leitor', ', '), el('span', 'filtro-n', String(n)), el('span', 'so-leitor', n === 1 ? ' projeto' : ' projetos'));
      b.setAttribute('aria-pressed', String(op === null));
      b.addEventListener('click', () => {
        estado[chave] = op;
        for (const x of botoes) x.setAttribute('aria-pressed', String(x === b));
        aplicar();
      });
      botoes.push(b);
      fs.append(b);
    }
    return { fs, botoes, vale: botoes.length > 2 };
  }
  const gCat = grupo('Grupo', 'Todos', CATEGORIAS, 'categoria', (c) => dados.filter((d) => d.categoria === c).length);
  const gFer = grupo('Ferramenta', 'Todas', FERRAMENTAS, 'ferramenta', (f) => dados.filter((d) => d.ferramentas.includes(f)).length);

  // Nenhum resultado
  const vazio = el('div', 'vazio');
  vazio.hidden = true;
  vazio.append(el('p', '', 'Nenhum projeto com essa busca e esses filtros.'));
  const limpar = el('button', 'botao', 'Limpar busca e filtros');
  limpar.type = 'button';
  limpar.addEventListener('click', () => {
    campo.value = '';
    estado.busca = '';
    estado.categoria = null;
    estado.ferramenta = null;
    for (const g of [gCat, gFer]) for (const b of g.botoes) b.setAttribute('aria-pressed', String(b.dataset.valor === ''));
    aplicar();
    campo.focus();
  });
  vazio.append(limpar);

  area.append(busca);
  // No celular os botões ocupariam uma tela inteira: ficam num painel que abre e fecha.
  const mais = el('details', 'mais-filtros');
  const resumo = el('summary', '', 'Filtrar por grupo e ferramenta');
  mais.append(resumo);
  if (gCat.vale) mais.append(gCat.fs);
  if (gFer.vale) mais.append(gFer.fs);
  mais.open = matchMedia('(min-width: 60rem)').matches;
  if (mais.childElementCount > 1) area.append(mais);
  area.hidden = false;
  document.querySelector('.indice').after(vazio);

  function aplicar() {
    const termos = normal(estado.busca).split(/\s+/).filter(Boolean);
    let n = 0;
    for (const d of dados) {
      const ok = (!estado.categoria || d.categoria === estado.categoria)
        && (!estado.ferramenta || d.ferramentas.includes(estado.ferramenta))
        && termos.every((t) => d.texto.includes(t));
      d.li.hidden = !ok;
      if (ok) n += 1;
    }
    const filtrando = termos.length || estado.categoria || estado.ferramenta;
    contagem.textContent = filtrando
      ? `${n} de ${total} projetos`
      : `${total} projetos`;
    vazio.hidden = n > 0;
    const ativos = [estado.categoria, estado.ferramenta].filter(Boolean);
    resumo.textContent = 'Filtrar por grupo e ferramenta' + (ativos.length ? `: ${ativos.join(', ')}` : '');
    // grupo sem nenhuma linha visível some junto com o título
    for (const g of grupos) g.hidden = !g.querySelector('.item:not([hidden])');
  }

  let espera;
  campo.addEventListener('input', () => {
    clearTimeout(espera);
    espera = setTimeout(() => { estado.busca = campo.value; aplicar(); }, 150);
  });
}
