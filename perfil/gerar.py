"""Gera os SVGs do perfil (estilo terminal). Uso: python gerar.py <pasta das fontes> <saída> <dados.json>
Fonte Overpass (licença OFL) embutida só com as letras usadas; o texto mono usa a fonte do sistema."""
import base64, io, json, os, re, sys
from html import escape
from fontTools.ttLib import TTFont
from fontTools import subset

FONTES, SAIDA, DADOS = sys.argv[1:4]
os.makedirs(SAIDA, exist_ok=True)
F, F2, L = '#0b0d14', '#12141d', '#262a38'
BR, SU, AP = '#f3f4fa', '#b4b8c8', '#8088a0'
ROXO, CIANO, VERDE, ROSA, LARANJA, OURO = '#a78bfa', '#22d3ee', '#4ade80', '#f472b6', '#fb923c', '#fbbf24'
W = 880


def fonte(peso, letras):
    f = TTFont(f'{FONTES}/overpass-latin-{peso}-normal.woff2')
    o = subset.Options(); o.flavor = 'woff2'; s = subset.Subsetter(o); s.populate(text=letras); s.subset(f)
    b = io.BytesIO(); f.flavor = 'woff2'; f.save(b)
    return f"@font-face{{font-family:O;font-weight:{peso};src:url(data:font/woff2;base64,{base64.b64encode(b.getvalue()).decode()})}}"


_c = {}
def larg(s, tam, peso):
    f = _c.setdefault(peso, TTFont(f'{FONTES}/overpass-latin-{peso}-normal.woff2')); m, h = f.getBestCmap(), f['hmtx']
    assert all(ord(c) in m for c in s), [c for c in s if ord(c) not in m]
    return sum(h[m[ord(c)]][0] for c in s) * tam / f['head'].unitsPerEm


def t(x, y, s, tam=17, peso=400, cor=BR, anc='start'):
    larg(s, tam, peso)
    return f'<text class="o" x="{x}" y="{y}" font-size="{tam}" font-weight="{peso}" fill="{cor}" text-anchor="{anc}">{escape(s)}</text>'


def m(x, y, s, tam=14, cor=SU, esp=0, peso=400, anc='start'):
    w = len(s) * (tam * .6 + esp); x = x - w if anc == 'end' else x - w / 2 if anc == 'middle' else x
    return f'<text class="m" x="{x:.1f}" y="{y}" font-size="{tam}" fill="{cor}" style="font-weight:{peso}" textLength="{w:.1f}" xml:space="preserve">{escape(s)}</text>'


def quebra(s, tam, peso, maxw):
    ls, l = [], ''
    for p in s.split():
        if l and larg(l + ' ' + p, tam, peso) > maxw: ls.append(l); l = p
        else: l = (l + ' ' + p).strip()
    return ls + [l]


def caixa(w, h, r=12, f=F2): return f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{r}" fill="{f}" stroke="{L}" stroke-width="1.5"/>'


def salva(nome, w, h, titulo, corpo, css=''):
    us = {}
    for p, s in re.findall(r'class="o"[^>]*font-weight="(\d+)"[^>]*>([^<]*)<', corpo): us[p] = us.get(p, '') + s.replace('&amp;', '&')
    css = ''.join(fonte(p, s) for p, s in us.items()) + ".o{font-family:O,'Segoe UI',Arial,sans-serif}.m{font-family:ui-monospace,'Cascadia Code',Consolas,Menlo,monospace}" + css + '@media(prefers-reduced-motion:reduce){*{animation:none!important}}'
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(titulo)}"><title>{escape(titulo)}</title><style>{css}</style>{corpo}</svg>'
    open(f'{SAIDA}/{nome}.svg', 'w', encoding='utf8', newline='\n').write(svg)


PISCA = '.p{animation:p 1.1s steps(1) infinite}@keyframes p{50%{opacity:0}}'

# cabeçalho
frases = ['testando APIs com Postman e Newman', 'automatizando telas com Playwright', 'conferindo o banco de dados com SQL']
c = f'''<defs><linearGradient id="n"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="{ROXO}"/><stop offset="1" stop-color="{CIANO}"/></linearGradient>
<radialGradient id="a" cx="0" cy="0" r=".7"><stop offset="0" stop-color="{ROXO}" stop-opacity=".3"/><stop offset="1" stop-color="{ROXO}" stop-opacity="0"/></radialGradient>
<radialGradient id="b" cx="1" cy="1" r=".6"><stop offset="0" stop-color="{CIANO}" stop-opacity=".26"/><stop offset="1" stop-color="{CIANO}" stop-opacity="0"/></radialGradient>'''
for i, s in enumerate(frases): c += f'<clipPath id="c{i}"><rect class="d{i}" x="64" y="160" width="{len(s) * 9.6 + 2:.0f}" height="30"/></clipPath>'
c += f'</defs>{caixa(W, 290, 16, F)}<rect width="{W}" height="290" rx="16" fill="url(#a)"/><rect width="{W}" height="290" rx="16" fill="url(#b)"/>'
c += t(40, 92, 'Renato Bernardo', 54, 900, 'url(#n)') + f'<path d="M42 112h88" stroke="{ROXO}" stroke-width="4" stroke-linecap="round"/><path d="M140 112h26" stroke="{CIANO}" stroke-width="4" stroke-linecap="round"/>'
c += m(42, 144, 'QA TESTER · AUTOMAÇÃO DE TESTES', 13, ROXO, 1.6, 700) + m(42, 181, '>', 16, VERDE, 0, 700)
css = PISCA
for i, s in enumerate(frases):
    a, b = i * 33.33, (i + 1) * 33.33
    c += f'<g clip-path="url(#c{i})"><g class="f{i}"{" opacity=\'0\'" if i else ""}>' + m(64, 181, s, 16, BR) + '</g></g>'
    css += f'.f{i}{{animation:f{i} 13.5s steps(1) infinite}}@keyframes f{i}{{0%{{opacity:{0 if i else 1}}}{f"{a:.2f}%{{opacity:1}}" if i else ""}{min(b, 99.99):.2f}%{{opacity:0}}}}'
    css += f'.d{i}{{transform-origin:64px 0;animation:d{i} 13.5s linear infinite}}@keyframes d{i}{{0%,{a:.2f}%{{transform:scaleX(0);animation-timing-function:steps({len(s)})}}{a + 14:.2f}%,100%{{transform:scaleX(1)}}}}'
c += m(42, 226, 'PLAYWRIGHT · CYPRESS · POSTMAN · SQL · K6', 11, AP, 1.2)
c += f'<rect x="512" y="38" width="334" height="214" rx="10" fill="{F2}" stroke="{L}" stroke-width="1.5"/><path d="M512 66h334" stroke="{L}"/>'
for i, k in enumerate(('#ff5f57', '#febc2e', '#28c840')): c += f'<circle cx="{530 + i * 16}" cy="52" r="5" fill="{k}"/>'
c += m(679, 56, 'renato.spec.js', 11, AP, 0, 400, 'middle')
cod = [[('test', CIANO), ('(', SU), ("'renato é QA'", VERDE), (', () => {', SU)], [('  local', CIANO), ('  = ', SU), ("'Portugal'", VERDE), (';', SU)], [('  antes', CIANO), ('  = ', SU), ("'Marinha do Brasil'", VERDE), (';', SU)], [('  foco', CIANO), ('   = [', SU), ("'E2E'", VERDE), (', ', SU), ("'API'", VERDE), (', ', SU), ("'SQL'", VERDE), ('];', SU)], [('  expect', ROSA), ('(bugs)', SU), ('.toBe', ROSA), ('(', SU), ("'achados'", VERDE), (');', SU)], [('});', SU)]]
for i, ln in enumerate(cod):
    y, x = 92 + i * 22, 546; c += m(526, y, str(i + 1), 10, '#5b6178')
    for s, k in ln: c += m(x, y, s, 12.5, k); x += len(s) * 7.5
c += f'<g class="ok">' + m(526, 236, '✓ 1 passou', 12.5, VERDE, 0, 700) + '</g>'
salva('cabecalho', W, 290, 'Renato Bernardo, QA Tester, automação de testes. Portugal. Antes, Marinha do Brasil.', c, css + '.ok{animation:ok 13.5s infinite}@keyframes ok{0%,8%{opacity:0}12%,100%{opacity:1}}')

# títulos de seção
for i, (arq, cmd, rot) in enumerate([('sobre', 'whoami', 'SOBRE'), ('resultados', 'cat resultados.log', 'RESULTADOS'), ('projetos', 'ls projetos/ --qa', 'PROJETOS DE QA'), ('apps', 'ls apps/ --destaque', 'APLICAÇÕES'), ('carreira', 'git log --carreira', 'TRAJETÓRIA'), ('stack', 'cat stack.json', 'TECNOLOGIAS'), ('testes', 'npm test -- --resumo', 'QUALIDADE'), ('contato', './contato.sh', 'CONTATO')]):
    c = caixa(W, 50, 10) + f'<rect x="0" y="13" width="4" height="24" rx="2" fill="{ROXO}"/>' + m(22, 30, f'{i + 1:02}', 12, ROXO)
    c += m(54, 31, 'renato@github', 14, VERDE) + m(54 + 13 * 8.4, 31, ':~$', 14, AP) + m(54 + 17 * 8.4, 31, cmd, 14, BR, 0, 700)
    c += f'<rect class="p" x="{54 + (17.8 + len(cmd)) * 8.4:.0f}" y="17" width="9" height="18" fill="{ROXO}"/>' + m(W - 22, 30, rot, 11, AP, 1.2, 400, 'end')
    salva('t-' + arq, W, 50, f'{i + 1:02} {rot.capitalize()}', c, PISCA)

# sobre
foto = base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'foto.jpg'), 'rb').read()).decode()
c = caixa(W, 336, 14) + f'<defs><clipPath id="ft"><circle cx="762" cy="98" r="68"/></clipPath><linearGradient id="an" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{ROXO}"/><stop offset="1" stop-color="{CIANO}"/></linearGradient></defs>'
c += f'<image x="676" y="22" width="200" height="200" clip-path="url(#ft)" href="data:image/jpeg;base64,{foto}"/><circle cx="762" cy="98" r="70" fill="none" stroke="url(#an)" stroke-width="4"/>'; y = 52
for l in quebra('Passei mais de 20 anos na Marinha do Brasil cuidando de eletrônica, redes e comunicações, em sistemas que não podiam falhar. Hoje uso esse mesmo método para encontrar defeitos em software antes do usuário.', 21, 400, 610): c += t(40, y, l, 21); y += 31
y += 14
c += f'<path d="M40 {y - 4}h800" stroke="{L}" stroke-width="1.5"/><path d="M40 {y - 4}h56" stroke="{ROXO}" stroke-width="4" stroke-linecap="round"/>'; y += 34
for k, (cor, a, b) in enumerate([(CIANO, 'AGORA', 'Portfólio de QA com projetos públicos e testados no GitHub Actions'), (ROXO, 'ANTES', 'Marinha do Brasil, 1997 a 2026: submarinos, Antártica e monitoramento'), (VERDE, 'FORMAÇÃO', 'Pós em Análise de Sistemas e pós em Engenharia Elétrica (Automação)'), (ROSA, 'ESTUDO', 'Automação com Playwright, testes de API e inteligência artificial'), (LARANJA, 'BUSCO', 'Vaga de QA')]):
    c += f'<path d="M47 {y - 12}l6 6-6 6-6-6z" fill="{cor}"/>' + m(66, y - 1, a, 13, cor, 1.3, 700) + t(196, y, b, 18, 400, '#dfe2ec'); y += 33
print('sobre fim', y); salva('sobre', W, y - 2, 'Mais de 20 anos na Marinha do Brasil cuidando de eletrônica, redes e comunicações. Agora: portfólio de QA. Formação: pós em Análise de Sistemas e em Engenharia Elétrica (Automação). Busco vaga de QA.', c.replace('height="334.5"', f'height="{y - 3.5}"'))

# resultados
c = ''
for i, (cor, n, rot, tit, sub, d) in enumerate([(OURO, '19', 'BUGS', 'documentados', 'em 4 projetos de QA', 'Com passos para repetir, gravidade e resultado esperado'), (SU, '10/10', 'DEFEITOS', 'apanhados no CI', 'em 2 projetos de QA', 'Colocados de propósito para provar que os testes funcionam'), (CIANO, '1,8s', 'CELULAR', 'eram 4,6 s', 'app FitConectGymr', 'Tempo de carregamento medido e reduzido')]):
    x = i * 300; c += f'<g transform="translate({x} 0)"><rect x=".75" y="1" width="278.5" height="196" rx="12" fill="{F2}" stroke="{L}" stroke-width="1.5"/><path d="M8 2h264" stroke="{cor}" stroke-width="4" stroke-linecap="round"/>'
    c += f'<circle class="g" cx="56" cy="62" r="39" fill="none" stroke="{cor}" stroke-opacity=".45" stroke-width="1.5" stroke-dasharray="2 7" style="transform-origin:56px 62px"/><circle cx="56" cy="62" r="31" fill="{cor}" fill-opacity=".14" stroke="{cor}" stroke-width="2"/>'
    c += t(56, 68, n, 20 if len(n) < 5 else 17, 900, cor, 'middle') + m(108, 55, rot, 12, cor, 1.3, 700) + t(108, 79, tit, 19, 700) + m(24, 126, sub, 12.5, AP)
    for k, l in enumerate(quebra(d, 16.5, 400, 236)): c += t(24, 151 + k * 21, l, 16.5, 400, '#dfe2ec')
    c += '</g>'
salva('resultados', W, 198, '19 bugs documentados em 4 projetos de QA. 10 de 10 defeitos colocados de propósito foram apanhados no CI, em 2 projetos. Carregamento no celular do FitConectGymr caiu de 4,6 para 1,8 segundo.', c, '.g{animation:g 24s linear infinite}@keyframes g{to{transform:rotate(360deg)}}')

# cartões
def cartao(nome, cor, area, tit, desc, tags, selo=None, estado='PÚBLICO'):
    w, h = 430, 226
    c = f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset=".3" stop-color="{F2}"/><stop offset="1" stop-color="{cor}" stop-opacity=".2"/></linearGradient><linearGradient id="h"><stop offset="0" stop-color="{cor}" stop-opacity="0"/><stop offset=".5" stop-color="{cor}"/><stop offset="1" stop-color="{cor}" stop-opacity="0"/></linearGradient></defs>'
    c += caixa(w, h, 13) + f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="13" fill="url(#g)"/><path d="M90 1.5h190" stroke="url(#h)" stroke-width="3"/>'
    c += m(24, 38, area, 11.5, cor, 1.2, 700) + f'<rect x="{w - 98}" y="20" width="78" height="25" rx="12.5" fill="{VERDE}" fill-opacity=".12" stroke="{VERDE}" stroke-opacity=".5"/><circle cx="{w - 86}" cy="32.5" r="3" fill="{VERDE}"/>' + m(w - 78, 36.5, estado, 10.5, VERDE, .4, 700)
    c += t(24, 76, tit, 25, 900); lt = larg(tit, 25, 900)
    if selo:
        ws = len(selo) * 6.9 + 18; assert 24 + lt + 14 + ws < w - 16, (nome, selo)
        c += f'<rect x="{24 + lt + 14:.0f}" y="57" width="{ws:.0f}" height="24" rx="12" fill="{cor}" fill-opacity=".14" stroke="{cor}" stroke-opacity=".6"/>' + m(24 + lt + 23, 73, selo, 11.5, cor, 0, 700)
    ls = quebra(desc, 17, 400, 382); assert len(ls) <= 3, (nome, ls)
    for k, l in enumerate(ls): c += t(24, 108 + k * 24, l, 17, 400, '#d3d6e2')
    x = 24
    for g in tags:
        wt = len(g) * 6.9 + 22; c += f'<rect x="{x}" y="182" width="{wt:.0f}" height="26" rx="13" fill="{cor}" fill-opacity=".13" stroke="{cor}" stroke-opacity=".5"/>' + m(x + 11, 199, g, 11.5, cor); x = round(x + wt + 8)
    assert x < w - 10, (nome, x)
    salva(nome, w, h, f'{tit}. {desc} {", ".join(tags)}', c)

cartao('storelab', ROXO, 'TODAS AS CAMADAS · CI', 'QA Store Lab', 'Loja virtual testada em tela, API, banco de dados e carga. O pipeline coloca 4 bugs de propósito e reprova se algum passar.', ['Cypress', 'Postman', 'SQL', 'k6', 'Docker'], '★ DESTAQUE')
cartao('e2e', CIANO, 'E2E · PAGE OBJECT', 'Loja virtual E2E', 'Login, vitrine e compra em Chromium, Firefox e celular emulado: 21 cenários e 63 execuções por rodada.', ['Playwright', 'Gherkin', 'CI'])
cartao('api', VERDE, 'API · CONTRATO', 'Testes de API REST', 'Reservas de hotel: criar, editar, apagar, autenticar e enviar dados errados de propósito.', ['Playwright', 'JSON Schema', 'Ajv'], '7 BUGS')
cartao('finamoney', ROSA, 'CICLO COMPLETO · BDD', 'QA do FinaMoney', 'Do plano de teste ao relatório: exploratório, automação em Gherkin e comparação de telas.', ['Gherkin', 'Playwright', 'Issues'], '6 BUGS')
cartao('acessibilidade', LARANJA, 'WCAG 2.2 · INCLUSÃO', 'Acessibilidade', 'Confere se pessoas com deficiência conseguem usar os apps por teclado e leitor de tela.', ['axe-core', 'Playwright', 'WCAG'])
cartao('performance', OURO, 'CORE WEB VITALS', 'Performance', 'Mede a velocidade no computador e no celular 4G e barra o que deixa a página lenta.', ['LCP', 'CLS', 'INP', 'Playwright'])
cartao('autoqa', CIANO, 'FERRAMENTA ONLINE', 'Teste seu site', 'Digite um endereço e um navegador real mede carregamento, erros, SEO e acessibilidade.', ['Playwright', 'Express', 'Docker'])
cartao('desfibriladores', ROSA, 'UTILIDADE PÚBLICA', 'Desfibriladores', 'Mapa mundial com mais de 370 mil desfibriladores, com endereço e rota até o mais próximo.', ['JavaScript', 'Mapas', '106 testes'])
cartao('parada', VERDE, 'VIAGEM DE CARRO', 'Parada Certa', 'Planeja viagens em qualquer país: combustível, pedágios e paradas na hora certa.', ['JavaScript', 'Mapas', '111 testes'])
cartao('voicebridge', ROXO, 'ACESSIBILIDADE · IA', 'VoiceBridge', 'Assistente por voz acessível que responde com GPT e também funciona sem internet.', ['JavaScript', 'GPT', 'Voz'])

# cartão largo do Auto Test Cypress, com o selo de segurança do projeto
import math
def guilhoche(raio, alt, n, cor, giro):
    p = ''
    for i in range(7):
        f = i / 7 * math.tau; pts = []
        for k in range(n * 9):
            a = k / (n * 9) * math.tau; r = raio + alt * math.sin(n * a + f) * (.62 + .38 * math.cos(3 * a - f)); pts.append(f'{r * math.cos(a):.1f} {r * math.sin(a):.1f}')
        p += 'M' + 'L'.join(pts) + 'Z'
    return f'<path class="{giro}" d="{p}" fill="none" stroke="{cor}" stroke-width=".8"/>'
LIMA, w, h = '#d6ff57', 880, 244
c = f'<defs><radialGradient id="g" cx=".84" cy=".5" r=".55"><stop offset="0" stop-color="{ROXO}" stop-opacity=".34"/><stop offset="1" stop-color="{ROXO}" stop-opacity="0"/></radialGradient></defs>' + caixa(w, h, 13) + f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="13" fill="url(#g)"/><path d="M26 1.5h150" stroke="{LIMA}" stroke-width="3" stroke-linecap="round"/>'
c += m(26, 42, 'SEGURANÇA DE LOGIN · API E TELA', 12, LIMA, 1.2, 700) + t(26, 86, 'Auto Test Cypress', 32, 900)
for k, l in enumerate(quebra('Oito ataques contra uma API com login por token: vencido, falsificado, de outra pessoa. São 68 testes, que também acharam os 6 defeitos plantados na API.', 18.5, 400, 560)): c += t(26, 122 + k * 26, l, 18.5, 400, '#d3d6e2')
x = 26
for g in ['Cypress', 'API', 'JWT', 'axe-core', 'GitHub Actions']:
    wt = len(g) * 6.9 + 22; c += f'<rect x="{x}" y="198" width="{wt:.0f}" height="26" rx="13" fill="{LIMA}" fill-opacity=".1" stroke="{LIMA}" stroke-opacity=".5"/>' + m(x + 11, 215, g, 11.5, LIMA); x = round(x + wt + 8)
c += f'<g transform="translate(744 122)"><circle r="106" fill="none" stroke="{L}" stroke-width="3"/><circle class="v" r="106" fill="none" stroke="{LIMA}" stroke-width="3" pathLength="100" stroke-dasharray="100" transform="rotate(-90)"/>' + guilhoche(88, 10, 18, '#ffb35c', 'r1') + guilhoche(64, 11, 13, LIMA, 'r2') + guilhoche(43, 7, 10, '#74cbff', 'r1') + t(0, 3, '8/8', 21, 900, BR, 'middle') + t(0, 18, 'barrados', 12, 400, BR, 'middle') + '</g>'
salva('autotest', w, h, 'Auto Test Cypress. 68 testes contra uma API com login por token. Oito ataques barrados e 6 defeitos plantados encontrados.', c, '.r1{animation:r 60s linear infinite}.r2{animation:r 80s linear infinite reverse}@keyframes r{to{transform:rotate(360deg)}}.v{animation:v 30s linear infinite}@keyframes v{from{stroke-dashoffset:0}to{stroke-dashoffset:-100}}')

# trajetória
c = caixa(W, 262, 14) + f'<path d="M52 44V222" stroke="{L}" stroke-width="3"/>'
for i, (cor, a, b, d) in enumerate([(ROSA, '2026', 'QA em Portugal', 'Projetos de teste e automação no GitHub'), (CIANO, '2019', 'Encarregado de Monitoramento e Eletrônica', 'Marinha, Ceará'), (VERDE, '2018', 'Encarregado de Eletrônica e Comunicações', 'Marinha, Antártica'), (ROXO, '2003', 'Supervisor de Redes e Eletrônica', 'Marinha, submarinos'), (LARANJA, '1997', 'Marinha do Brasil', 'Início da carreira')]):
    y = 44 + i * 44.5; c += f'<circle cx="52" cy="{y}" r="7.5" fill="{F2}" stroke="{cor}" stroke-width="3.5"/>' + m(78, y + 5, a, 15, cor, 0, 700) + t(140, y + 6, b, 19, 700); c += t(156 + larg(b, 19, 700), y + 6, d, 17, 400, SU)
salva('carreira', W, 262, 'Trajetória: 1997 Marinha do Brasil; 2003 supervisor de redes e eletrônica em submarinos; 2018 eletrônica e comunicações na Antártica; 2019 monitoramento e eletrônica no Ceará; 2026 QA em Portugal', c)

# bugs e linguagens
c = caixa(W, 226, 14) + m(26, 38, 'BUGS DOCUMENTADOS POR PROJETO', 12, ROXO, 1.2, 700) + m(W - 26, 38, '19 no total', 12, AP, 0, 400, 'end')
for i, (n, v, cor) in enumerate([('API Restful Booker', 7, VERDE), ('FinaMoney', 6, ROSA), ('QA Store Lab', 3, ROXO), ('SauceDemo', 3, CIANO)]):
    y = 76 + i * 37; c += t(26, y + 6, n, 17.5, 400) + f'<rect x="206" y="{y - 9}" width="600" height="18" rx="4" fill="#1c1f2b"/><rect class="b" style="animation-delay:{i * .15}s" x="206" y="{y - 9}" width="{v / 7 * 600:.0f}" height="18" rx="4" fill="{cor}"/>' + t(826, y + 7, str(v), 20, 900)
salva('bugs', W, 226, 'Bugs documentados por projeto: API Restful Booker 7, FinaMoney 6, QA Store Lab 3, SauceDemo 3', c, '.b{transform-origin:206px 0;animation:b 1.2s ease-out backwards}@keyframes b{from{transform:scaleX(0)}}')
soma, nr = {}, 0
for r in json.load(open(DADOS, encoding='utf8'))['data']['user']['repositories']['nodes']:
    tot = sum(e['size'] for e in r['languages']['edges'])
    if tot:
        nr += 1
        for e in r['languages']['edges']: k = e['node']['name']; a = soma.setdefault(k, [0, e['node']['color']]); a[0] += e['size'] / tot
tops = sorted(soma.items(), key=lambda q: -q[1][0]); ls = [(k, v[0] / nr, v[1]) for k, v in tops[:5]]; ls.append(('Outras', 1 - sum(q[1] for q in ls), '#6b7280')); print(nr, ls)
c = caixa(W, 138, 14) + m(26, 38, 'LINGUAGENS MAIS USADAS', 12, ROXO, 1.2, 700) + m(W - 26, 38, f'média entre {nr} projetos públicos', 12, AP, 0, 400, 'end') + '<defs><clipPath id="z"><rect x="26" y="56" width="828" height="14" rx="7"/></clipPath></defs><g clip-path="url(#z)">'; x = 26
for k, v, cor in ls: c += f'<rect x="{x:.1f}" y="56" width="{v * 828 - 2:.1f}" height="14" fill="{cor}"/>'; x += v * 828
c += '</g>'; x = 26
for k, v, cor in ls: s = f'{v * 100:.0f}%'; c += f'<circle cx="{x + 6}" cy="102" r="6" fill="{cor}"/>' + t(x + 20, 108, k, 17) + m(x + 28 + larg(k, 17, 400), 107, s, 13, SU); x += larg(k, 17, 400) + 76
assert x < W, x
salva('linguagens', W, 138, 'Linguagens mais usadas: ' + ', '.join(f'{k} {v * 100:.0f}%' for k, v, _ in ls), c)

# rodapé
c = f'<defs><linearGradient id="q"><stop offset="0" stop-color="{ROXO}"/><stop offset="1" stop-color="{CIANO}"/></linearGradient></defs>' + m(W / 2, 22, '✓ todos os testes passaram · obrigado pela visita', 13, '#6d5bd0', 0, 700, 'middle')
for i, o in enumerate((.35, .6)): c += f'<path class="w{i}" d="M-220 {62 + i * 14}' + ''.join(f' q55 {-16 if k % 2 else 16} 110 0' for k in range(14)) + f' V120 H-220Z" fill="url(#q)" opacity="{o}"/>'
salva('rodape', W, 110, 'Obrigado pela visita', c, '.w0{animation:w 9s linear infinite}.w1{animation:w 14s linear infinite reverse}@keyframes w{to{transform:translateX(220px)}}')
print(sum(os.path.getsize(f'{SAIDA}/{f}') for f in os.listdir(SAIDA)) // 1024, 'KB')
