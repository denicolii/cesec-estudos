# -*- coding: utf-8 -*-
"""Currículo completo do CESEC (Ensino Fundamental e Ensino Médio).

Cada tópico recebe um slug estável, usado para salvar o progresso.
Os tópicos são exatamente os blocos do edital, divididos em aulas curtas.
"""

from __future__ import annotations

import re
import unicodedata


def _slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text


def _subject(base_slug, name, icon, topics, color=None):
    return {
        "base_slug": base_slug,
        "name": name,
        "icon": icon,
        "color": color or "#6d5efc",
        "topics": topics,
    }


def _topic(name, query=None):
    return {"name": name, "query": query}


BASE_TRACKS = [
    {
        "slug": "ef",
        "name": "Ensino Fundamental",
        "short": "Fundamental",
        "tagline": "Trilha A · Do 6º ao 9º ano",
        "description": "Base completa do edital CESEC para concluir o Ensino Fundamental.",
        "areas": [
            {
                "slug": "linguagens",
                "name": "Linguagem e Códigos",
                "icon": "✍️",
                "subjects": [
                    _subject("portugues", "Língua Portuguesa", "📖", [
                        _topic("Textos informativos: jornal, revista, propaganda e charge"),
                        _topic("Textos literários: crônica, poema e conto"),
                        _topic("Pontuação"),
                        _topic("Acentuação gráfica e sílaba tônica"),
                        _topic("Sintaxe: sujeito, predicado e transitividade verbal"),
                        _topic("Termos ligados ao nome e ao verbo"),
                        _topic("Concordância nominal e verbal"),
                        _topic("Regência nominal e verbal"),
                        _topic("Ortografia: hífen, porquês, maiúsculas e S/Z/Ç"),
                        _topic("Figuras de linguagem I: comparação, metáfora, metonímia"),
                        _topic("Figuras de linguagem II e conotação/denotação"),
                        _topic("Dissertação, descrição e narração"),
                        _topic("Interpretação de textos e coesão"),
                    ], "#e4572e"),
                    _subject("arte", "Arte", "🎨", [
                        _topic("Artes visuais: teoria da forma e composição"),
                        _topic("Artes audiovisuais bi e tridimensionais"),
                        _topic("Dança: plano, peso, espaço, tempo e ritmo"),
                        _topic("Música: fontes sonoras e voz"),
                        _topic("Música: história, melodia, harmonia e ritmo"),
                        _topic("Teatro: espaço cênico e história"),
                        _topic("Teatro: ação dramática e improvisação"),
                    ], "#b14aed"),
                    _subject("educacao-fisica", "Educação Física", "🏃", [
                        _topic("Esportes: história, fundamentos e regras"),
                        _topic("Esportes: tática, riscos e benefícios"),
                        _topic("Esporte educacional, de rendimento e de participação"),
                        _topic("Hidratação, vestuário e alimentação"),
                        _topic("Inclusão, ética, jogos e brincadeiras"),
                        _topic("Capoeira: origem e fundamentos"),
                        _topic("Ginástica: origem e fundamentos"),
                        _topic("Dança e diversidade cultural"),
                    ], "#22a06b"),
                    _subject("ingles", "Inglês", "🇬🇧", [
                        _topic("Greetings e expressões de polidez"),
                        _topic("Nouns: gênero, plural regular e irregular"),
                        _topic("Articles: the, a/an"),
                        _topic("Adjectives e cardinal/ordinal numbers"),
                        _topic("Verbs: present, past e future"),
                        _topic("Modal verbs"),
                        _topic("Conditional case"),
                        _topic("Adverbs, genitive case e question tags"),
                        _topic("Interpretação de textos e vocabulário"),
                    ], "#2563eb"),
                ],
            },
            {
                "slug": "matematica",
                "name": "Matemática",
                "icon": "➗",
                "subjects": [
                    _subject("matematica", "Matemática", "➗", [
                        _topic("Sistema de numeração decimal: ordens e classes"),
                        _topic("Operações com números naturais"),
                        _topic("Divisibilidade, múltiplos e divisores"),
                        _topic("Números primos, MMC e MDC"),
                        _topic("Números inteiros relativos: módulo e operações"),
                        _topic("Frações: operações e comparações"),
                        _topic("Números decimais: operações e comparações"),
                        _topic("Razão, proporção e regra de três"),
                        _topic("Porcentagem e juros simples"),
                        _topic("Conversão de unidades de medida"),
                        _topic("Área e perímetro de figuras planas"),
                        _topic("Razões trigonométricas no triângulo retângulo"),
                        _topic("Figuras planas, polígonos, lados e ângulos"),
                        _topic("Poliedros e corpos redondos"),
                        _topic("Expressões algébricas e produtos notáveis"),
                        _topic("Fatoração"),
                        _topic("Equações do 1º grau"),
                        _topic("Equações do 2º grau"),
                        _topic("Tabelas e gráficos: segmentos, colunas e setores"),
                        _topic("Média aritmética"),
                        _topic("Contagem e probabilidade simples"),
                    ], "#0ea5e9"),
                ],
            },
            {
                "slug": "humanas",
                "name": "Ciências Humanas",
                "icon": "🌍",
                "subjects": [
                    _subject("historia", "História", "🏛️", [
                        _topic("Estudo da História e fontes históricas"),
                        _topic("Formação da sociedade brasileira"),
                        _topic("Povos indígenas, africanos e Consciência Negra"),
                        _topic("Conjuração Mineira e vinda da Família Real"),
                        _topic("Primeiro Reinado e Regência"),
                        _topic("Segundo Reinado, Abolição e imigração"),
                        _topic("Café, industrialização e República Velha"),
                        _topic("Canudos e movimentos sociais"),
                        _topic("Era Vargas"),
                        _topic("Brasil de 1946 a 1964"),
                        _topic("Governos militares"),
                        _topic("Nova República e Constituição de 1988"),
                        _topic("Brasil contemporâneo e problemas sociais"),
                    ], "#d97706"),
                    _subject("geografia", "Geografia", "🗺️", [
                        _topic("Paisagem natural e cultural"),
                        _topic("Universo e sistema solar"),
                        _topic("Continentes e oceanos"),
                        _topic("Coordenadas geográficas: latitude e longitude"),
                        _topic("Natureza e ação humana"),
                        _topic("Clima e tempo: pressão, umidade e temperatura"),
                        _topic("Oceanos, mares e bacias hidrográficas"),
                        _topic("Plataforma continental e lagos"),
                    ], "#0d9488"),
                ],
            },
            {
                "slug": "natureza",
                "name": "Ciências da Natureza",
                "icon": "🔬",
                "subjects": [
                    _subject("ciencias", "Ciências", "🔬", [
                        _topic("Ar: composição, estados físicos e poluição"),
                        _topic("Água: propriedades, estados e preservação"),
                        _topic("Solo: composição, poluição e conservação"),
                        _topic("Classificação dos seres vivos"),
                        _topic("Botânica básica: raiz, caule, folha e flor"),
                        _topic("Invertebrados e verminoses / Aedes aegypti"),
                        _topic("Vertebrados"),
                        _topic("Ecologia: fatores bióticos e abióticos"),
                        _topic("Cadeia alimentar e relações ecológicas"),
                        _topic("Corpo humano: células e tecidos"),
                        _topic("Sistemas digestório e respiratório"),
                        _topic("Sistema circulatório e urinário"),
                        _topic("Sistema endócrino e sensorial"),
                        _topic("Sistema reprodutor e locomotor"),
                        _topic("Higiene, saúde e doenças"),
                        _topic("Matéria e energia: átomo e tabela periódica"),
                        _topic("Substâncias simples e compostas"),
                        _topic("Meio ambiente: queimadas, desmatamento e reciclagem"),
                        _topic("Camada de ozônio e efeito estufa"),
                    ], "#16a34a"),
                ],
            },
        ],
    },
    {
        "slug": "em",
        "name": "Ensino Médio",
        "short": "Médio",
        "tagline": "Trilha B · Ensino Médio completo",
        "description": "Todo o conteúdo do edital CESEC para concluir o Ensino Médio.",
        "areas": [
            {
                "slug": "linguagens",
                "name": "Linguagens e Códigos",
                "icon": "✍️",
                "subjects": [
                    _subject("portugues", "Língua Portuguesa", "📖", [
                        _topic("Interpretação de texto e elementos da comunicação"),
                        _topic("Tipologias textuais e funções da linguagem"),
                        _topic("Ortografia e fonética: separação silábica e acentuação"),
                        _topic("Morfologia: estrutura e formação de palavras"),
                        _topic("Classes gramaticais e flexão nominal"),
                        _topic("Flexão verbal"),
                        _topic("Sintaxe: termos da oração"),
                        _topic("Colocação pronominal"),
                        _topic("Concordância verbal e nominal"),
                        _topic("Regência verbal e nominal, crase"),
                        _topic("Classificação das orações"),
                        _topic("Semântica: sinônimos, antônimos, homônimos e parônimos"),
                        _topic("Figuras de linguagem, conotação e denotação"),
                        _topic("Pontuação e redação dissertativa"),
                    ], "#e4572e"),
                    _subject("literatura", "Literatura", "📚", [
                        _topic("Gêneros literários"),
                        _topic("Trovadorismo"),
                        _topic("Classicismo e literatura informativa"),
                        _topic("Barroco e Arcadismo"),
                        _topic("Romantismo: poesia no Brasil"),
                        _topic("Romantismo: prosa no Brasil"),
                        _topic("Realismo e Naturalismo"),
                        _topic("Parnasianismo e Simbolismo"),
                        _topic("Modernismo: antecedentes e características"),
                        _topic("Modernismo: as gerações"),
                    ], "#9d174d"),
                    _subject("ingles", "Inglês", "🇬🇧", [
                        _topic("Articles e WH-questions"),
                        _topic("Greetings e verbos regulares e irregulares"),
                        _topic("Verbos auxiliares e tempos verbais"),
                        _topic("Graus dos adjetivos e numerais"),
                        _topic("Preposições e caso genitivo"),
                        _topic("Too, also, either, neither e advérbios"),
                        _topic("Vocabulário e interpretação de textos"),
                    ], "#2563eb"),
                    _subject("espanhol", "Espanhol", "🇪🇸", [
                        _topic("Vocabulário cotidiano e artigos"),
                        _topic("Contrações e numerais"),
                        _topic("Pronomes pessoais, possessivos e interrogativos"),
                        _topic("Demonstrativos, adjetivos e plural"),
                        _topic("Verbos regulares e irregulares"),
                        _topic("Modo indicativo"),
                        _topic("Subjuntivo, imperativo e gerúndio"),
                    ], "#c026d3"),
                    _subject("educacao-fisica", "Educação Física", "🏃", [
                        _topic("Esportes e jogos"),
                        _topic("Capoeira e ginástica"),
                        _topic("Dança e expressão corporal"),
                    ], "#22a06b"),
                    _subject("arte", "Arte", "🎨", [
                        _topic("Arte na Pré-história e Antiguidade"),
                        _topic("Arte na Idade Média"),
                        _topic("Arte Moderna"),
                        _topic("Arte Contemporânea"),
                        _topic("Teatro, música e dança"),
                        _topic("Fotografia"),
                    ], "#b14aed"),
                ],
            },
            {
                "slug": "matematica",
                "name": "Matemática",
                "icon": "➗",
                "subjects": [
                    _subject("matematica", "Matemática", "➗", [
                        _topic("Conjuntos numéricos: N, Z, Q, I e R; intervalos"),
                        _topic("Potências de dez e notação científica"),
                        _topic("Razão, proporção e regra de três"),
                        _topic("Porcentagem e juros simples"),
                        _topic("Produto cartesiano e noção de função"),
                        _topic("Função do 1º grau"),
                        _topic("Função do 2º grau"),
                        _topic("Função exponencial"),
                        _topic("Logaritmos"),
                        _topic("Progressão aritmética (PA)"),
                        _topic("Progressão geométrica (PG)"),
                        _topic("Matrizes"),
                        _topic("Determinantes de 1ª, 2ª e 3ª ordem"),
                        _topic("Análise combinatória"),
                        _topic("Probabilidade"),
                        _topic("Trigonometria no triângulo retângulo"),
                        _topic("Círculo trigonométrico"),
                        _topic("Funções e relações trigonométricas"),
                        _topic("Relações métricas no triângulo e na circunferência"),
                        _topic("Áreas de figuras planas"),
                        _topic("Volumes: prisma, pirâmide, cilindro e cone"),
                        _topic("Plano cartesiano e distância entre pontos"),
                        _topic("Ponto médio e equação da reta"),
                        _topic("Paralelismo, perpendicularismo e distância ponto-reta"),
                        _topic("Estatística: tabelas e gráficos"),
                        _topic("Médias, mediana e moda"),
                    ], "#0ea5e9"),
                ],
            },
            {
                "slug": "humanas",
                "name": "Ciências Humanas",
                "icon": "🌍",
                "subjects": [
                    _subject("filosofia", "Filosofia", "🧠", [
                        _topic("Mito e filosofia grega"),
                        _topic("Períodos da filosofia"),
                        _topic("Teoria do conhecimento, verdade e razão"),
                        _topic("Lógica e metafísica"),
                        _topic("Ciência e razão instrumental"),
                        _topic("Ética, moral e liberdade"),
                        _topic("Cultura e etnografia"),
                        _topic("Estética e arte"),
                        _topic("Filosofia política e Estado"),
                        _topic("Regimes políticos"),
                        _topic("Pensamento brasileiro"),
                    ], "#7c3aed"),
                    _subject("sociologia", "Sociologia", "👥", [
                        _topic("Indivíduo e sociedade"),
                        _topic("Diversidade e desigualdade social no Brasil"),
                        _topic("Cultura, trabalho e violência"),
                        _topic("Globalização"),
                        _topic("Cidadania e participação política"),
                        _topic("Organização do Estado brasileiro"),
                    ], "#db2777"),
                    _subject("historia", "História", "🏛️", [
                        _topic("Antiguidade Oriental: Egito, Mesopotâmia, Hebreus, Fenícios e Persas"),
                        _topic("Grécia Antiga"),
                        _topic("Roma Antiga"),
                        _topic("Idade Média: bárbaros, Bizâncio e Islã"),
                        _topic("Feudalismo, cruzadas e Igreja"),
                        _topic("Idade Moderna: monarquias e expansão marítima"),
                        _topic("Renascimento e Reformas"),
                        _topic("Revolução Industrial e Iluminismo"),
                        _topic("Independência dos Estados Unidos"),
                        _topic("Revolução Francesa"),
                        _topic("Independências na América"),
                        _topic("Imperialismo e Primeira Guerra Mundial"),
                        _topic("Entreguerras, totalitarismo e Segunda Guerra"),
                        _topic("ONU e Guerra Fria"),
                        _topic("Brasil Colônia"),
                        _topic("Brasil Império"),
                        _topic("Brasil República até os dias atuais"),
                    ], "#d97706"),
                    _subject("geografia", "Geografia", "🗺️", [
                        _topic("Nova Ordem Mundial e conflitos"),
                        _topic("Leste Europeu, China e Cuba"),
                        _topic("Continentes e países desenvolvidos e subdesenvolvidos"),
                        _topic("Comércio mundial e população"),
                        _topic("Meio ambiente e indústria"),
                        _topic("Energia e elementos naturais"),
                        _topic("Brasil: localização e divisão política"),
                        _topic("Brasil: relevo, clima, vegetação e hidrografia"),
                        _topic("Brasil: população, migrações e urbanização"),
                        _topic("Agropecuária e estrutura fundiária"),
                        _topic("Indústria, energia, transportes e comunicações"),
                    ], "#0d9488"),
                ],
            },
            {
                "slug": "natureza",
                "name": "Ciências da Natureza",
                "icon": "🔬",
                "subjects": [
                    _subject("biologia", "Biologia", "🧬", [
                        _topic("Citologia: organização celular"),
                        _topic("Trocas com o meio e divisão celular"),
                        _topic("Fotossíntese e bioenergética"),
                        _topic("Obtenção de energia e calorias"),
                        _topic("Ecologia e ciclos biogeoquímicos"),
                        _topic("Decompositores e degradação ambiental"),
                        _topic("Genética: Leis de Mendel"),
                        _topic("Reprodução e variabilidade"),
                        _topic("Tecnologias genéticas"),
                        _topic("Evolução"),
                        _topic("Reinos dos seres vivos"),
                        _topic("Saúde e doenças infectocontagiosas"),
                    ], "#16a34a"),
                    _subject("fisica", "Física", "⚛️", [
                        _topic("Energia e fontes de energia"),
                        _topic("Calor, temperatura e dilatação"),
                        _topic("Mudanças de fase e propagação de calor"),
                        _topic("Termodinâmica e máquinas térmicas"),
                        _topic("Movimento uniforme e movimento uniformemente variado"),
                        _topic("Leis de Newton"),
                        _topic("Quantidade de movimento e força centrípeta"),
                        _topic("Gravitação e hidrostática"),
                        _topic("Óptica: luz e cores"),
                        _topic("Ondulatória: ondas e som"),
                        _topic("Ondas eletromagnéticas"),
                        _topic("Eletricidade: eletrização, força e campo"),
                        _topic("Corrente, resistores e circuitos"),
                        _topic("Potência, efeito Joule e magnetismo"),
                        _topic("Física moderna: radioatividade e efeito fotoelétrico"),
                    ], "#f59e0b"),
                    _subject("quimica", "Química", "🧪", [
                        _topic("Propriedades e constituição da matéria"),
                        _topic("Modelos atômicos e tabela periódica"),
                        _topic("Ligações químicas e interações intermoleculares"),
                        _topic("Transformações químicas e cinética"),
                        _topic("Termoquímica e entalpia"),
                        _topic("Equilíbrio químico"),
                        _topic("Soluções e quantidade de matéria (mol)"),
                        _topic("pH, acidez, basicidade e neutralização"),
                        _topic("Propriedades coligativas"),
                        _topic("Combustíveis fósseis e funções orgânicas"),
                    ], "#ef4444"),
                ],
            },
        ],
    },
]


# ---------------------------------------------------------------------------
# Processamento: cria slugs únicos e índices de busca rápida.
# ---------------------------------------------------------------------------
TRACKS = []
TRACKS_BY_SLUG = {}
SUBJECTS_BY_SLUG = {}
TOPICS_BY_SLUG = {}
TOPICS_BY_SUBJECT = {}
SUBJECTS_BY_TRACK = {}


def _build():
    for track in BASE_TRACKS:
        t = {
            "slug": track["slug"],
            "name": track["name"],
            "short": track["short"],
            "tagline": track["tagline"],
            "description": track["description"],
            "areas": [],
        }
        SUBJECTS_BY_TRACK[t["slug"]] = []
        for area in track["areas"]:
            a = {
                "slug": area["slug"],
                "name": area["name"],
                "icon": area["icon"],
                "subjects": [],
                "topic_count": 0,
            }
            for subject in area["subjects"]:
                sub_slug = f"{track['slug']}-{subject['base_slug']}"
                s = {
                    "slug": sub_slug,
                    "base_slug": subject["base_slug"],
                    "name": subject["name"],
                    "icon": subject["icon"],
                    "color": subject["color"],
                    "track_slug": track["slug"],
                    "track_name": track["name"],
                    "area_slug": area["slug"],
                    "area_name": area["name"],
                    "topics": [],
                }
                for idx, topic in enumerate(subject["topics"], start=1):
                    topic_slug = f"{sub_slug}-{idx:02d}"
                    topic_obj = {
                        "slug": topic_slug,
                        "name": topic["name"],
                        "index": idx,
                        "subject_slug": sub_slug,
                        "subject_name": subject["name"],
                        "subject_icon": subject["icon"],
                        "subject_color": subject["color"],
                        "area_slug": area["slug"],
                        "area_name": area["name"],
                        "track_slug": track["slug"],
                        "track_name": track["name"],
                        "query": topic.get("query") or f"{topic['name']} {subject['name']} aula",
                    }
                    s["topics"].append(topic_obj)
                    TOPICS_BY_SLUG[topic_slug] = topic_obj
                a["subjects"].append(s)
                a["topic_count"] += len(s["topics"])
                SUBJECTS_BY_SLUG[sub_slug] = s
                TOPICS_BY_SUBJECT[sub_slug] = s["topics"]
                SUBJECTS_BY_TRACK[t["slug"]].append(s)
            t["areas"].append(a)
        TRACKS.append(t)
        TRACKS_BY_SLUG[t["slug"]] = t


_build()


def all_topics(track_slug: str | None = None):
    if track_slug:
        for subject in SUBJECTS_BY_TRACK.get(track_slug, []):
            yield from subject["topics"]
    else:
        for track in TRACKS:
            for area in track["areas"]:
                for subject in area["subjects"]:
                    yield from subject["topics"]


def all_subjects(track_slug: str | None = None):
    if track_slug:
        return list(SUBJECTS_BY_TRACK.get(track_slug, []))
    result = []
    for track in TRACKS:
        result.extend(SUBJECTS_BY_TRACK[track["slug"]])
    return result


def get_track(slug: str):
    return TRACKS_BY_SLUG.get(slug)


def get_subject(slug: str):
    return SUBJECTS_BY_SLUG.get(slug)


def get_topic(slug: str):
    return TOPICS_BY_SLUG.get(slug)


def get_area(track_slug: str, area_slug: str):
    track = TRACKS_BY_SLUG.get(track_slug)
    if not track:
        return None
    for area in track["areas"]:
        if area["slug"] == area_slug:
            return area
    return None


def topic_count(track_slug: str | None = None) -> int:
    return sum(1 for _ in all_topics(track_slug))


def subject_count(track_slug: str | None = None) -> int:
    return len(all_subjects(track_slug))
