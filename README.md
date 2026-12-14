# Portfólio de Luan Carvalho

Site pessoal publicado em https://carvalhoo3.github.io/. HTML, CSS e JavaScript sem etapa de build.

## Como adicionar ou mostrar um projeto

A lista de projetos vem do arquivo `projetos.json`. O script `projetos.py` escreve no `index.html`, entre os marcadores `<!-- nome:inicio -->` e `<!-- nome:fim -->`:

- `achados`: os três números do topo (um link para a faixa de cada vitrine);
- `stack`: a frase "SQL e Python em N dos M projetos", contada a partir dos projetos;
- `vitrines`: as três faixas com pergunta, número, decisão e imagem do painel, mais a linha "Também construí";
- `projetos`: o índice com uma linha por projeto, em grupos;
- `ferramentas`: a contagem de SQL, Python, Power BI e painéis na seção Sobre.

A página mostra todos os projetos mesmo sem JavaScript. O `js/projetos.js` só acrescenta a busca, os filtros e a contagem.

| Campo | O que é |
|---|---|
| `slug` | nome do repositório no GitHub |
| `titulo` | título do projeto |
| `frase` | uma ou duas frases sobre os dados e a pergunta |
| `destaques` | até 3 números, cada um com `numero` e `texto` (o primeiro aparece na linha do índice) |
| `tecnologias` | lista de ferramentas usadas; dela saem os filtros SQL, Python, Power BI e Automação |
| `github` | link do repositório |
| `painel` | link do painel; se ficar vazio, o botão não aparece |
| `rotulo_painel` | texto do link quando ele abre uma página e não um painel (ex.: `Página`); esse projeto fica fora da contagem de painéis |
| `categoria` | grupo do índice: `Decisão para empresa`, `Dados públicos do Brasil`, `Economia e dinheiro` ou `Ferramentas e produto` |
| `destaque` | `true` nos projetos que têm `vitrine` (vai para "Em destaque" no README do perfil) |
| `vitrine` | só nos 3 do topo: `ordem`, `destaque` (posição do número na lista `destaques`), `nome_curto`, `rotulo`, `pergunta`, `decisao`, `imagem` e `imagem_alt`. Os textos só podem repetir números que já estão no próprio projeto: se não, o `gerar` se recusa |
| `tambem_construi` | `true` põe o projeto na linha "Também construí", abaixo das vitrines |
| `perfil` / `perfil_en` | frase curta da tabela do README do perfil, em português e em inglês |
| `em_breve` | `true` esconde o projeto do site e do perfil |

Comandos (Python do `.venv`, dentro desta pasta):

```
python projetos.py preencher <slug>   # lê README.md, linkedin.txt e resultados/numeros.json do projeto
python projetos.py publicar <slug>    # tira o em_breve e gera o index.html
python projetos.py gerar              # só gera o index.html de novo
python projetos.py perfil <pasta>     # atualiza a tabela do README do perfil (README.md, README.en.md, sem-movimento.md)
```

O `preencher` só completa campos vazios (com `--forcar` sobrescreve) e nunca mexe no `em_breve`. Os destaques vêm da lista `destaques` do `numeros.json` quando existe; se não existe, ele tira um rascunho das frases da descrição do LinkedIn e avisa para revisar. Todo número dos destaques precisa existir no `numeros.json`: se não existir, o `preencher` avisa e o `publicar` se recusa.

## Rodar no computador

Os módulos JavaScript não carregam com o arquivo aberto direto (file://). Sirva a pasta:

```
python -m http.server 8000
```

e abra http://localhost:8000.

## Arquivos

- `index.html`: a página
- `css/estilo.css`: cores, fontes e layout
- `js/projetos.js`: busca, filtros e contagem sobre as linhas que já estão no HTML
- `projetos.py`: preenche o `projetos.json`, gera o topo, as vitrines e o índice no `index.html` e a tabela do perfil
- `img/vitrine-*.webp`: topo do painel de cada vitrine (tirado dos prints de cada projeto)
- `og.png`: imagem de prévia para LinkedIn e WhatsApp
