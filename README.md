# Portfólio de Luan Carvalho

Site pessoal publicado em https://carvalhoo3.github.io/. HTML, CSS e JavaScript sem etapa de build.

## Como adicionar ou mostrar um projeto

A lista de projetos vem do arquivo `projetos.json`. O script `projetos.py` escreve os cartões direto no `index.html` (entre `<!-- projetos:inicio -->` e `<!-- projetos:fim -->`), então a página mostra todos os projetos mesmo sem JavaScript. O `js/projetos.js` só acrescenta a busca, os filtros e a contagem.

| Campo | O que é |
|---|---|
| `slug` | nome do repositório no GitHub |
| `titulo` | título do projeto |
| `frase` | uma ou duas frases sobre os dados e a pergunta |
| `destaques` | até 3 números, cada um com `numero` e `texto` (o primeiro ganha o grifo amarelo e aparece na lista) |
| `tecnologias` | lista de ferramentas usadas; dela saem os filtros SQL, Python, Power BI e Automação |
| `github` | link do repositório |
| `painel` | link do painel; se ficar vazio, o botão não aparece |
| `categoria` | `Para empresas`, `Dados públicos do Brasil`, `Economia`, `Engenharia de dados`, `Análise` ou `Para uso pessoal` |
| `destaque` | `true` põe o projeto na faixa "Em destaque" (use de 3 a 6) |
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
- `js/cena.js`: gráfico de barras 3D do topo (three.js 0.180.0 pelo jsDelivr)
- `js/projetos.js`: busca, filtros e contagem sobre os cartões que já estão no HTML
- `projetos.py`: preenche o `projetos.json`, gera os cartões no `index.html` e a tabela do perfil
- `img/hero-reserva.png`: imagem mostrada quando o 3D não carrega
- `og.png`: imagem de prévia para LinkedIn e WhatsApp
