"""Cuida da lista de projetos do portfólio a partir do projetos.json.

Rodar com o Python do .venv, de dentro desta pasta:

  python projetos.py preencher <slug>   lê README.md, resultados/numeros.json e linkedin.txt
                                        do projeto e preenche os campos vazios (não publica)
  python projetos.py publicar <slug>    tira o "em_breve" (só quando a mestre mandar) e gera
  python projetos.py gerar              escreve os cartões no index.html (funciona sem JavaScript)
  python projetos.py perfil <pasta>     atualiza a tabela do README do perfil (3 arquivos)

Opções: --pasta-projetos <dir> (padrão: a pasta acima desta), --forcar (preencher sobrescreve).
Nenhum número é escrito sem existir no numeros.json do projeto.
"""
import html
import json
import os
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
JSON = AQUI / "projetos.json"
INDEX = AQUI / "index.html"
GITHUB = "https://github.com/CarvalhoO3/"
PAGES = "https://carvalhoo3.github.io/"

# grupos pelo que cada projeto prova (campo "categoria" do projetos.json)
CATEGORIAS = ["Decisão para empresa", "Dados públicos do Brasil", "Economia e dinheiro",
              "Ferramentas e produto"]
CATEGORIAS_EN = {"Decisão para empresa": "Business decisions", "Dados públicos do Brasil": "Brazilian public data",
                 "Economia e dinheiro": "Economy and money", "Ferramentas e produto": "Tools and product"}
FERRAMENTAS = ["SQL", "Python", "Power BI", "Automação"]
# tecnologias que todo painel usa e não ajudam a escolher
SEM_INTERESSE = {"html", "css", "javascript", "html5", "css3", "html/css", "html/css/javascript"}


# ---------- utilidades ----------

def ler_json():
    return json.loads(JSON.read_text(encoding="utf-8"))


def escrever(arq, texto):
    """Grava num arquivo temporário e troca de uma vez (não deixa arquivo pela metade)."""
    tmp = arq.with_name(arq.name + ".tmp")
    tmp.write_text(texto, encoding="utf-8")
    os.replace(tmp, arq)


def salvar_json(dados):
    escrever(JSON, json.dumps(dados, ensure_ascii=False, indent=2) + "\n")


def achar(dados, slug):
    for p in dados["projetos"]:
        if p["slug"] == slug:
            return p
    sys.exit(f"Slug não está no projetos.json: {slug}")


def ferramentas(p):
    """SQL, Python, Power BI e Automação, a partir das tecnologias (ou do campo 'ferramentas')."""
    if p.get("ferramentas"):
        return [f for f in FERRAMENTAS if f in p["ferramentas"]]
    t = " ".join(p.get("tecnologias") or []).lower()
    achadas = []
    if "sql" in t:
        achadas.append("SQL")
    if "python" in t or "pandas" in t:
        achadas.append("Python")
    if "power bi" in t or "dax" in t:
        achadas.append("Power BI")
    if any(k in t for k in ("github actions", "automa", "n8n", "agendad")):
        achadas.append("Automação")
    return achadas


def publicados(dados):
    return [p for p in dados["projetos"] if not p.get("em_breve") and p.get("titulo")]


def ordenar(projs):
    """Categoria na ordem de CATEGORIAS; dentro dela, destaques primeiro e depois a ordem do JSON."""
    pos = {c: i for i, c in enumerate(CATEGORIAS)}
    return sorted(enumerate(projs), key=lambda ip: (pos.get(ip[1].get("categoria"), 99),
                                                    not ip[1].get("destaque"), ip[0]))


# ---------- números: conferir contra o numeros.json ----------

# sinal de menos só quando não é hífen de faixa ("2016-2026" dá 2016 e 2026, não -2026)
NUM = re.compile(r"(?:(?<![\w/\-−])[-−])?(?:\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?)")


def para_float(token):
    sinal = -1.0 if token[:1] in "-−" else 1.0
    token = token.lstrip("-−")
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?", token):
        token = token.replace(".", "")
    return sinal * float(token.replace(",", "."))


def valores(obj):
    """Todos os números que aparecem no numeros.json (em texto ou em número)."""
    if isinstance(obj, dict):
        for v in obj.values():
            yield from valores(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from valores(v)
    elif isinstance(obj, bool):
        return
    elif isinstance(obj, (int, float)):
        yield float(obj)
    elif isinstance(obj, str):
        # "4,28 mi" no numeros.json vale 4.280.000; "12 mil" vale 12.000
        for m in NUM.finditer(obj):
            depois = obj[m.end():]
            escala = 1e6 if re.match(r"\s*mi\b", depois) else 1e3 if re.match(r"\s*mil\b", depois) else 1
            yield DoTexto(para_float(m.group()) * escala)


class DoTexto(float):
    """Número que já veio escrito em texto no numeros.json ("0,5%", "4,28 mi"): vale como está."""


def numero_existe(token, depois, base):
    """O número do texto existe na base? Aceita arredondamento; 'mi'/'mil' dividem o valor
    da base; fração x 100 só quando o texto diz '%' e a base guarda o número cru (não texto)."""
    alvo = para_float(token)
    casas = len(token.split(",")[1]) if "," in token else 0
    escala = 1e6 if re.match(r"\s*mi\b", depois) else 1e3 if re.match(r"\s*mil\b", depois) else 1
    pct = depois.startswith("%")
    for v in base:
        cands = [v / escala]
        if pct and not isinstance(v, DoTexto):
            cands.append(v * 100)
        for cand in cands:
            if round(cand, casas) == alvo:
                return True
    return False


def numeros_sem_fonte(texto, base):
    faltam = []
    for m in NUM.finditer(texto):
        if not numero_existe(m.group(), texto[m.end():], base):
            faltam.append(m.group())
    return faltam


# ---------- preencher a partir dos arquivos do projeto ----------

def secoes_linkedin(txt):
    """Divide o linkedin.txt nos blocos TÍTULO, DESCRIÇÃO e POST."""
    blocos, atual = {}, None
    for linha in txt.splitlines():
        cab = re.match(r"^(T[ÍI]TULO|DESCRI[ÇC][ÃA]O|POST)\b", linha.strip().upper())
        if cab:
            atual = cab.group(1)[0]  # T, D ou P
            blocos[atual] = []
        elif atual:
            blocos[atual].append(linha)
    return {k: "\n".join(v).strip() for k, v in blocos.items()}


def readme_partes(txt):
    titulo = next((l[2:].strip() for l in txt.splitlines() if l.startswith("# ")), "")
    frase = ""
    for par in re.split(r"\n\s*\n", txt.split("\n## ")[0]):
        par = par.strip()
        if par and not par.startswith(("#", "!", "**[", "[", "<", "|")):
            frase = " ".join(par.split())
            break
    return titulo, frase


def primeira_frase(descricao):
    m = re.match(r"(.+?[.!?])(?:\s+[A-ZÀ-Ú]|$)", " ".join(descricao.split()))
    return m.group(1) if m else ""


def tecnologias_de(descricao):
    m = re.search(r"Tecnologias:\s*(.+)", descricao)
    if not m:
        return []
    # tira os parênteses antes de separar: "Firebase (Auth, Firestore)" é um item só
    lista = re.sub(r"\s*\([^)]*\)", "", m.group(1).strip().rstrip("."))
    itens = re.split(r",\s*|;\s*|\s+e\s+", lista)
    saida = []
    for it in itens:
        it = it.strip()
        if "power bi" in it.lower():
            it = "Power BI"
        if it and it.lower() not in SEM_INTERESSE and it not in saida:
            saida.append(it)
    return saida


def destaques_de(numeros, descricao, base):
    """1º: lista pronta em numeros.json ('destaques' ou 'portfolio.destaques').
    2º: rascunho tirado das frases da descrição do LinkedIn (revisar o texto)."""
    pronto = numeros.get("destaques") or (numeros.get("portfolio") or {}).get("destaques")
    if pronto:
        return [{"numero": d["numero"], "texto": d["texto"]} for d in pronto][:3], False
    candidatos = []
    texto = re.split(r"O que pratiquei:", descricao)[0]
    for i, frase in enumerate(re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Ú])", texto)):
        for m in NUM.finditer(frase):
            num, antes, resto = m.group(), frase[:m.start()], frase[m.end():]
            suf = re.match(r"%|\s*mi\b|\s*mil\b", resto)
            if suf:
                num += suf.group()
                resto = resto[suf.end():]
            if antes.endswith("R$ "):
                num = "R$ " + num
            if re.match(r"\s*(?:a|e|de|até)\s+\d", resto) or re.match(r"[/\-]", resto) or re.search(r"[/\-]$", antes):
                continue  # faixa de datas ou de valores, não é destaque
            if not numero_existe(m.group(), frase[m.end():], base):
                continue
            # peso: porcentagem > dinheiro, decimal ou milhar > inteiro pequeno (que fica de fora)
            peso = 3 if "%" in num else 2 if ("R$" in num or "," in num or "." in num or " mi" in num) else 0
            if peso == 0 and para_float(m.group()) < 100:
                continue
            legenda = re.split(r",\s|[;:()]|\.(?=\s|$)", resto.strip(), maxsplit=1)[0].strip()
            legenda = " ".join(legenda.split()[:14])
            if len(legenda.split()) < 2:
                continue
            candidatos.append((peso, i, m.start(), {"numero": num, "texto": legenda}))
    escolhidos, vistos = [], set()
    for peso, i, pos, d in sorted(candidatos, key=lambda c: (-c[0], c[1], c[2])):
        if d["numero"] not in vistos:
            escolhidos.append((i, pos, d))
            vistos.add(d["numero"])
        if len(escolhidos) == 3:
            break
    achados = [d for _, _, d in sorted(escolhidos, key=lambda c: (c[0], c[1]))]
    return achados, True


def preencher(dados, slug, pasta, forcar):
    p = achar(dados, slug)
    raiz = pasta / slug
    if not raiz.is_dir():
        sys.exit(f"Pasta do projeto não existe: {raiz}")
    arq_num = raiz / "resultados" / "numeros.json"
    numeros = json.loads(arq_num.read_text(encoding="utf-8")) if arq_num.exists() else {}
    base = list(valores(numeros))
    readme = (raiz / "README.md").read_text(encoding="utf-8") if (raiz / "README.md").exists() else ""
    lk = secoes_linkedin((raiz / "linkedin.txt").read_text(encoding="utf-8")) \
        if (raiz / "linkedin.txt").exists() else {}
    titulo_rd, frase_rd = readme_partes(readme)
    avisos = []

    novos = {
        "titulo": lk.get("T", "").splitlines()[0].strip() if lk.get("T") else titulo_rd,
        "frase": primeira_frase(lk.get("D", "")) or frase_rd,
        "tecnologias": tecnologias_de(lk.get("D", "")),
        "github": GITHUB + slug,
        "painel": PAGES + slug + "/painel.html" if (raiz / "painel.html").exists() else "",
    }
    dest, rascunho = destaques_de(numeros, lk.get("D", ""), base)
    novos["destaques"] = dest
    if rascunho and dest:
        avisos.append("destaques tirados da descrição do LinkedIn: revise o texto de cada um")

    for campo, valor in novos.items():
        # com --forcar, o painel some do cartão se o painel.html não existe mais
        if (valor or (forcar and campo == "painel")) and (forcar or not p.get(campo)):
            p[campo] = valor

    # conferência: todo número dos destaques precisa existir no numeros.json
    if p.get("frase") and numeros_sem_fonte(p["frase"], base):
        avisos.append("frase com número que não está no numeros.json (pode ser data ou período): "
                      + ", ".join(numeros_sem_fonte(p["frase"], base)))
    for d in p.get("destaques") or []:
        faltam = numeros_sem_fonte(d["numero"] + " " + d["texto"], base)
        if faltam:
            avisos.append(f"número sem fonte no numeros.json: {', '.join(faltam)} em \"{d['numero']} {d['texto']}\"")
    falta = [n for n in ("README.md", "linkedin.txt", "resultados/numeros.json") if not (raiz / n).exists()]
    if falta:
        avisos.append("faltam arquivos: " + ", ".join(falta))
    vazios = [c for c in ("titulo", "frase", "destaques", "tecnologias") if not p.get(c)]
    if vazios:
        avisos.append("campos ainda vazios: " + ", ".join(vazios))
    salvar_json(dados)
    print(json.dumps(p, ensure_ascii=False, indent=2))
    for a in avisos:
        print("AVISO:", a)
    return avisos


def publicar(dados, slug, pasta):
    p = achar(dados, slug)
    vazios = [c for c in ("titulo", "frase", "destaques", "tecnologias", "github") if not p.get(c)]
    if vazios:
        sys.exit(f"Não publiquei {slug}: campos vazios: {', '.join(vazios)}. Rode 'preencher' antes.")
    arq_num = pasta / slug / "resultados" / "numeros.json"
    if not arq_num.exists():
        sys.exit(f"Não publiquei {slug}: não achei {arq_num} para conferir os números.")
    base = list(valores(json.loads(arq_num.read_text(encoding="utf-8"))))
    for d in p["destaques"]:
        faltam = numeros_sem_fonte(d["numero"] + " " + d["texto"], base)
        if faltam:
            sys.exit(f"Não publiquei {slug}: número sem fonte no numeros.json: {', '.join(faltam)}")
    # monta a página antes de gravar: se algo falhar (link, marcadores), nada muda
    p["em_breve"] = False
    try:
        pagina = montar_index(dados)
    except SystemExit:
        p["em_breve"] = True
        raise
    pagina_antiga = INDEX.read_text(encoding="utf-8")
    escrever(INDEX, pagina)
    try:
        salvar_json(dados)
    except Exception:
        escrever(INDEX, pagina_antiga)  # volta a página para continuar igual ao JSON
        p["em_breve"] = True
        raise
    print(f"{slug}: em_breve = false; index.html com {len(publicados(dados))} projetos publicados")


# ---------- HTML estático (lido também pelo js/projetos.js) ----------

def e(t):
    return html.escape(t or "", quote=True)


def url_segura(url):
    """Só links https:// entram no HTML (barra javascript: e outros esquemas)."""
    if not re.match(r"https://[^\s/\"'<>]+", url or ""):
        sys.exit(f"Link recusado (precisa começar com https://): {url!r}")
    return url


def juntar(itens):
    """'SQL, Python e Power BI' (sem ponto do meio)."""
    itens = list(itens)
    return " e ".join([", ".join(itens[:-1]), itens[-1]]) if len(itens) > 1 else "".join(itens)


def link(url, texto, titulo, classe=""):
    cl = f' class="{classe}"' if classe else ""
    return (f'<a{cl} href="{e(url_segura(url))}">{e(texto)}'
            f'<span class="so-leitor">: {e(titulo)}</span></a>')


def links_html(p):
    partes = []
    if p.get("painel"):
        partes.append(link(p["painel"], p.get("rotulo_painel") or "Painel", p["titulo"]))
    if p.get("github"):
        partes.append(link(p["github"], "Código", p["titulo"]))
    return f'<p class="item-links">{"".join(partes)}</p>' if partes else ""


def vitrines(dados):
    vs = [p for p in publicados(dados) if p.get("vitrine")]
    return sorted(vs, key=lambda p: p["vitrine"]["ordem"])


def numero_vitrine(p):
    return p["destaques"][p["vitrine"]["destaque"]]


def conferir_vitrine(p):
    """Os textos da vitrine só podem repetir números que já estão no próprio projeto."""
    v = p["vitrine"]
    base = list(valores([p.get("frase"), p.get("titulo"), p.get("destaques")]))
    for campo in ("rotulo", "pergunta", "decisao"):
        faltam = numeros_sem_fonte(v.get(campo, ""), base)
        if faltam:
            sys.exit(f"Vitrine de {p['slug']}: número sem fonte em '{campo}': {', '.join(faltam)}")


def achados_html(dados):
    """Os 3 achados do topo: cada um é um link só, para a faixa do projeto mais abaixo."""
    lis = []
    for p in vitrines(dados):
        conferir_vitrine(p)
        v, d = p["vitrine"], numero_vitrine(p)
        lis.append(f'<li><a class="achado" href="#vitrine-{e(p["slug"])}">'
                   f'<span class="achado-numero"><span class="grifo">{e(d["numero"])}</span></span>'
                   f'<span class="achado-texto">{e(v["rotulo"])}</span>'
                   f'<span class="achado-projeto">{e(v["nome_curto"])} '
                   f'<span class="achado-ferramentas">{e(juntar(ferramentas(p)))}</span></span></a></li>')
    return f'<ul class="achados" aria-label="Três achados">{"".join(lis)}</ul>' if lis else ""


def vitrines_html(dados):
    blocos = []
    for p in vitrines(dados):
        v, d = p["vitrine"], numero_vitrine(p)
        outros = "".join(f'<li><span class="outro-numero">{e(x["numero"])}</span> {e(x["texto"])}</li>'
                         for i, x in enumerate(p["destaques"]) if i != v["destaque"])
        img = ""
        if v.get("imagem"):
            img = (f'<figure class="vitrine-imagem"><img src="{e(v["imagem"])}" alt="{e(v.get("imagem_alt"))}" '
                   'width="1120" height="700" loading="lazy" decoding="async"></figure>')
        botoes = []
        if p.get("painel"):
            botoes.append(link(p["painel"], "Abrir painel", p["titulo"], "botao botao-principal"))
        botoes.append(link(p["github"], "Ver o código no GitHub", p["titulo"], "botao"))
        blocos.append(
            f'<article class="vitrine" id="vitrine-{e(p["slug"])}" aria-labelledby="t-{e(p["slug"])}">'
            f'<div class="vitrine-texto"><h3 id="t-{e(p["slug"])}">{e(p["titulo"])}</h3>'
            f'<p class="vitrine-pergunta">{e(v["pergunta"])}</p>'
            f'<p class="vitrine-numero"><span class="grifo">{e(d["numero"])}</span></p>'
            f'<p class="vitrine-legenda">{e(d["texto"])}</p>'
            f'<p class="vitrine-decisao">{e(v["decisao"])}</p>'
            f'<ul class="vitrine-outros">{outros}</ul>'
            f'<p class="vitrine-ferramentas">{e(juntar(p.get("tecnologias") or []))}</p>'
            f'<div class="vitrine-links">{"".join(botoes)}</div></div>{img}</article>')
    tambem = [p for p in publicados(dados) if p.get("tambem_construi")]
    extra = ""
    if tambem:
        itens = "".join(
            f'<li><a href="#p-{e(p["slug"])}">{e(p["titulo"].split(":")[0])}</a>: '
            f'{e(p["destaques"][0]["numero"])} {e(p["destaques"][0]["texto"])}</li>' for p in tambem)
        extra = (f'<div class="tambem"><h3>Também construí</h3><ul>{itens}</ul></div>')
    return "".join(blocos) + extra


def contar(dados):
    projs = publicados(dados)
    n = {f: sum(f in ferramentas(p) for p in projs) for f in FERRAMENTAS}
    n["painel"] = sum(bool(p.get("painel")) and not p.get("rotulo_painel") for p in projs)
    return len(projs), n


def stack_frase(dados):
    total, n = contar(dados)
    if n["SQL"] == n["Python"]:
        return f"SQL e Python em {n['SQL']} dos {total} projetos."
    return f"SQL em {n['SQL']} e Python em {n['Python']} dos {total} projetos."


def ferramentas_html(dados):
    total, n = contar(dados)
    projs = publicados(dados)
    linhas = [("SQL", f"em {n['SQL']} dos {total} projetos"),
              ("Python", f"em {n['Python']} dos {total} projetos")]
    if n["Power BI"]:
        nomes = [p["titulo"].split(":")[0] for p in projs if "Power BI" in ferramentas(p)]
        linhas.append(("Power BI", f"em {n['Power BI']}: {juntar(nomes)}"))
    linhas.append(("Painel que abre no navegador", f"em {n['painel']} dos {total} projetos"))
    return "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in linhas)


def cartao_lista(p):
    """Uma linha do índice: título, ferramentas, o primeiro número e os links."""
    fer = ferramentas(p)
    if p.get("vitrine"):
        num = (f'<p class="item-numero"><a href="#vitrine-{e(p["slug"])}">no alto da página'
               f'<span class="so-leitor">: {e(p["titulo"])}</span></a></p>')
    else:
        d = (p.get("destaques") or [None])[0]
        num = (f'<p class="item-numero"><span class="item-n">{e(d["numero"])}</span> '
               f'<span class="item-legenda">{e(d["texto"])}</span></p>') if d else ""
    return (f'<li class="item" id="p-{e(p.get("slug"))}" data-categoria="{e(p.get("categoria"))}" '
            f'data-ferramentas="{e("|".join(fer))}"><div class="item-cabeca"><h4>{e(p["titulo"])}</h4>'
            f'<p class="item-ferramentas">{e(juntar(p.get("tecnologias") or fer))}</p></div>'
            f'{num}{links_html(p)}</li>')


def bloco_html(dados):
    projs = publicados(dados)
    if not projs:
        return ('<p class="aviso">Os projetos estão sendo publicados. Enquanto isso, veja o '
                '<a href="https://github.com/CarvalhoO3">GitHub</a>.</p>')
    total = len(projs)
    rotulo = "projeto" if total == 1 else "projetos"
    ordem = [p for _, p in ordenar(projs)]
    grupos = []
    for i, cat in enumerate(CATEGORIAS + sorted({p.get("categoria") or "" for p in projs} - set(CATEGORIAS))):
        grupo = [p for p in ordem if (p.get("categoria") or "") == cat]
        if not grupo:
            continue
        nome = cat or "Outros"
        grupos.append(f'<section class="grupo" aria-labelledby="g-{i}"><h3 id="g-{i}" class="subtitulo-lista">'
                      f'{e(nome)} <span class="grupo-n">{len(grupo)}</span></h3>'
                      f'<ul class="lista-projetos">{"".join(cartao_lista(p) for p in grupo)}</ul></section>')
    return (f'<div class="localizar"><p class="contagem" role="status" aria-live="polite" '
            f'data-total="{total}">{total} {rotulo}</p><div class="filtros-area" hidden></div></div>'
            f'<div class="indice">{"".join(grupos)}</div>')


MARCA_INI, MARCA_FIM = "<!-- projetos:inicio -->", "<!-- projetos:fim -->"


def trocar_entre(texto, ini, fim, novo, arquivo):
    if ini not in texto or fim not in texto:
        sys.exit(f"Marcadores {ini} / {fim} não encontrados em {arquivo}")
    antes, resto = texto.split(ini, 1)
    _, depois = resto.split(fim, 1)
    return f"{antes}{ini}\n{novo}\n{fim}{depois}"


def montar_index(dados):
    pagina = INDEX.read_text(encoding="utf-8")
    pagina = trocar_entre(pagina, MARCA_INI, MARCA_FIM, bloco_html(dados), INDEX)
    # blocos opcionais da página (topo, vitrines e contagem das ferramentas)
    for nome, bloco in (("achados", achados_html), ("vitrines", vitrines_html),
                        ("stack", stack_frase), ("ferramentas", ferramentas_html)):
        ini, fim = f"<!-- {nome}:inicio -->", f"<!-- {nome}:fim -->"
        if ini in pagina:
            pagina = trocar_entre(pagina, ini, fim, bloco(dados), INDEX)
    return pagina


def gerar(dados):
    escrever(INDEX, montar_index(dados))
    print(f"index.html: {len(publicados(dados))} projetos publicados")


# ---------- README do perfil (CarvalhoO3/CarvalhoO3) ----------

P_INI, P_FIM = "<!-- projetos-dados:inicio -->", "<!-- projetos-dados:fim -->"


def tabela(projs, en):
    cab = "| Project | What it does | Stack |" if en else "| Projeto | O que faz | Stack |"
    linhas = [cab, "|---|---|---|"]
    for p in projs:
        txt = p.get("perfil_en") if en else p.get("perfil")
        txt = txt or p["titulo"]
        txt = txt[:1].upper() + txt[1:]
        stack = " · ".join((p.get("tecnologias") or [])[:3])
        linhas.append(f"| [{p['slug']}]({p['github']}) | {txt} | {stack} |")
    return "\n".join(linhas)


def bloco_perfil(dados, en):
    projs = [p for _, p in ordenar(publicados(dados))]
    partes = []
    dest = [p for p in projs if p.get("destaque")]
    if dest:
        partes.append(("### Featured\n\n" if en else "### Em destaque\n\n") + tabela(dest, en))
    for cat in CATEGORIAS:
        grupo = [p for p in projs if p.get("categoria") == cat and not p.get("destaque")]
        if grupo:
            partes.append(f"### {CATEGORIAS_EN[cat] if en else cat}\n\n" + tabela(grupo, en))
    return "\n\n".join(partes)


def perfil(dados, pasta_perfil):
    sem_en = [p["slug"] for p in publicados(dados) if not p.get("perfil_en")]
    for nome, en in (("README.md", False), ("README.en.md", True), ("sem-movimento.md", False)):
        arq = Path(pasta_perfil) / nome
        arq.write_text(trocar_entre(arq.read_text(encoding="utf-8"), P_INI, P_FIM,
                                    bloco_perfil(dados, en), arq), encoding="utf-8")
        print(f"{nome}: tabela atualizada")
    if sem_en:
        print("AVISO: sem 'perfil_en' (o inglês usa o título em português):", ", ".join(sem_en))


def main(args):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    forcar = "--forcar" in args
    args = [a for a in args if a != "--forcar"]
    pasta = AQUI.parent
    if "--pasta-projetos" in args:
        i = args.index("--pasta-projetos")
        if i + 1 >= len(args):
            sys.exit("Falta a pasta depois de --pasta-projetos.\n\n" + __doc__)
        pasta = Path(args[i + 1])
        del args[i:i + 2]
    if not args:
        sys.exit(__doc__)
    dados = ler_json()
    cmd = args[0]
    if cmd == "preencher" and len(args) == 2:
        preencher(dados, args[1], pasta, forcar)
    elif cmd == "publicar" and len(args) == 2:
        publicar(dados, args[1], pasta)
    elif cmd == "gerar":
        gerar(dados)
    elif cmd == "perfil" and len(args) == 2:
        perfil(dados, args[1])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
