# -*- coding: utf-8 -*-
"""Banco de questões inicial do CESEC Estudos.

As questões foram escritas no estilo ENCCEJA/CESEC, com quatro alternativas,
gabarito e explicação curta. Questões de Matemática também são geradas por
modelos determinísticos (sempre com a resposta calculada pelo próprio código).
"""

from __future__ import annotations

import math
import random
from fractions import Fraction


QUESTIONS: list[dict] = []
_SEEN: set[str] = set()


def q(subject: str, prompt: str, options: list[str], answer: int, explanation: str, topic: str | None = None):
    item = {
        "subject_slug": subject,
        "topic_slug": topic,
        "prompt": prompt.strip(),
        "options": [str(o).strip() for o in options],
        "answer": int(answer),
        "explanation": explanation.strip(),
        "source": "Banco CESEC",
    }
    key = prompt.strip().lower()
    if key in _SEEN:
        return
    if not (0 <= item["answer"] < len(item["options"])):
        raise ValueError(f"Gabarito inválido: {prompt}")
    _SEEN.add(key)
    QUESTIONS.append(item)


def _br(x) -> str:
    if isinstance(x, Fraction):
        if x.denominator == 1:
            return str(x.numerator)
        return f"{x.numerator}/{x.denominator}"
    if isinstance(x, float) and x.is_integer():
        return str(int(x))
    if isinstance(x, float):
        return f"{x:.2f}".replace(".", ",")
    return str(x)


def _auto(subject, prompt, correct, distractors, explanation, seed):
    """Cria alternativas únicas e embaralha com semente fixa."""
    rng = random.Random(seed)
    correct = _br(correct)
    vals = [correct]
    for d in distractors:
        d = _br(d)
        if d not in vals:
            vals.append(d)
    delta = 1
    while len(vals) < 4:
        candidate = _br(Fraction(correct.replace(",", ".")) + delta) if _looks_number(correct) else f"{correct} ({delta})"
        if candidate not in vals:
            vals.append(candidate)
        delta += 1
    rng.shuffle(vals)
    q(subject, prompt, vals, vals.index(correct), explanation)


def _looks_number(value: str) -> bool:
    try:
        Fraction(value)
        return True
    except Exception:
        return False


# ===========================================================================
# ENSINO FUNDAMENTAL
# ===========================================================================

# --- Língua Portuguesa -----------------------------------------------------
q("ef-portugues",
  "A charge é um gênero que costuma circular em jornais e redes sociais. Qual é sua principal característica?",
  ["Apresentar apenas dados estatísticos em tabelas.",
   "Unir desenho e humor para fazer uma crítica social ou política.",
   "Narrar uma história longa com muitos personagens.",
   "Explicar passo a passo como montar um objeto."],
  1,
  "A charge combina linguagem visual e humor para criticar um fato atual, geralmente de forma irônica.",
  "ef-portugues-01")

q("ef-portugues",
  "A crônica é um texto literário que geralmente:",
  ["Relata um fato cotidiano com olhar pessoal e linguagem leve.",
   "Apresenta leis e artigos de forma jurídica.",
   "Lista produtos e preços de um supermercado.",
   "Descreve apenas paisagens de outro planeta."],
  0,
  "A crônica parte de situações do dia a dia e recebe um tratamento literário, muitas vezes com humor ou reflexão.",
  "ef-portugues-02")

q("ef-portugues",
  "Assinale a alternativa em que a pontuação está correta.",
  ["Maria, minha vizinha, chegou cedo.",
   "Maria minha vizinha, chegou cedo.",
   "Maria, minha vizinha chegou, cedo.",
   "Maria minha, vizinha chegou cedo."],
  0,
  "O aposto explicativo \"minha vizinha\" deve ficar entre vírgulas: Maria, minha vizinha, chegou cedo.",
  "ef-portugues-03")

q("ef-portugues",
  "Qual das palavras abaixo é proparoxítona?",
  ["Café", "Papel", "Médico", "Sofá"],
  2,
  "Médico é proparoxítona: a antepenúltima sílaba (mé) é a tônica. Todas as proparoxítonas são acentuadas.",
  "ef-portugues-04")

q("ef-portugues",
  "Assinale a frase com concordância verbal correta.",
  ["Fazem dois anos que ela estuda aqui.",
   "Faz dois anos que ela estuda aqui.",
   "Fazem dois ano que ela estuda aqui.",
   "Faz dois anos que ela estudam aqui."],
  1,
  "O verbo fazer, indicando tempo decorrido, é impessoal e fica na 3ª pessoa do singular: faz dois anos.",
  "ef-portugues-07")

q("ef-portugues",
  "Qual frase apresenta regência verbal correta segundo a norma culta?",
  ["Assistimos o filme ontem.",
   "Assistimos ao filme ontem.",
   "Assistimos no filme ontem.",
   "Assistimos com o filme ontem."],
  1,
  "No sentido de ver, o verbo assistir é transitivo indireto e exige a preposição a: assistir ao filme.",
  "ef-portugues-08")

q("ef-portugues",
  "Em \"Seus olhos são duas estrelas\", a figura de linguagem predominante é:",
  ["Comparação", "Metáfora", "Metonímia", "Eufemismo"],
  1,
  "Há uma metáfora: comparação implícita, sem uso de conectivo como \"como\", entre os olhos e estrelas.",
  "ef-portugues-10")

q("ef-portugues",
  "Leia: \"A menina abriu a janela e percebeu que a chuva havia parado. Sorriu, pegou a bicicleta e saiu.\" O trecho pertence principalmente a qual tipo textual?",
  ["Descrição", "Narração", "Dissertação", "Receita"],
  1,
  "Há ações em sequência (abriu, percebeu, sorriu, pegou, saiu), características da narração.",
  "ef-portugues-12")

# --- Arte ------------------------------------------------------------------
q("ef-arte",
  "Quais são elementos básicos das artes visuais usados na composição de uma imagem?",
  ["Ponto, linha, forma, cor e textura.",
   "Som, silêncio, compasso e melodia.",
   "Palco, figurino, texto e plateia.",
   "Peso, espaço, tempo e ritmo."],
  0,
  "Ponto, linha, forma, cor, textura e espaço são elementos fundamentais da composição visual.",
  "ef-arte-01")

q("ef-arte",
  "Uma pintura feita sobre uma tela plana é considerada uma obra:",
  ["Tridimensional", "Bidimensional", "Sonora", "Cênica"],
  1,
  "A tela possui altura e largura, mas não profundidade física relevante; por isso, a pintura é bidimensional.",
  "ef-arte-02")

q("ef-arte",
  "Na dança, os elementos que organizam o movimento incluem:",
  ["Plano, peso, espaço, tempo e ritmo.",
   "Prótons, elétrons e nêutrons.",
   "Sujeito, predicado e objeto.",
   "Massa, volume e densidade."],
  0,
  "A dança trabalha o corpo no espaço e no tempo, explorando plano, peso, fluência e ritmo.",
  "ef-arte-03")

q("ef-arte",
  "As quatro propriedades do som são:",
  ["Altura, intensidade, timbre e duração.",
   "Cor, forma, textura e linha.",
   "Peso, plano, espaço e ritmo.",
   "Prólogo, ato, cena e epílogo."],
  0,
  "Altura (grave/agudo), intensidade (forte/fraco), timbre (identidade da fonte) e duração (curto/longo) são as propriedades do som.",
  "ef-arte-04")

q("ef-arte",
  "O espaço cênico é:",
  ["O lugar onde a ação teatral acontece e é vista pelo público.",
   "Apenas o texto decorado pelos atores.",
   "O som produzido pela plateia.",
   "A maquiagem usada pelos personagens."],
  0,
  "Espaço cênico é o espaço organizado para a representação, podendo ser um palco tradicional ou qualquer ambiente adaptado.",
  "ef-arte-06")

# --- Educação Física -------------------------------------------------------
q("ef-educacao-fisica",
  "Uma partida oficial de futebol de campo é disputada por quantos jogadores em cada equipe?",
  ["7", "9", "11", "12"],
  2,
  "Cada equipe entra com 11 jogadores, incluindo o goleiro.",
  "ef-educacao-fisica-01")

q("ef-educacao-fisica",
  "Antes e durante a atividade física, a hidratação adequada:",
  ["Deve ser evitada para não pesar no estômago.",
   "Ajuda a repor líquidos perdidos pelo suor e a regular a temperatura corporal.",
   "Só é necessária em dias frios.",
   "Substitui completamente uma alimentação equilibrada."],
  1,
  "O corpo perde água e sais pelo suor. Beber água antes, durante e depois reduz o risco de desidratação.",
  "ef-educacao-fisica-04")

q("ef-educacao-fisica",
  "A capoeira é uma manifestação cultural afro-brasileira que combina:",
  ["Luta, dança, música e ginga.",
   "Natação, ciclismo e corrida.",
   "Apenas movimentos de ginástica artística.",
   "Apenas canto e teatro."],
  0,
  "A capoeira une luta, dança, música, ritmo e história de resistência afro-brasileira.",
  "ef-educacao-fisica-06")

q("ef-educacao-fisica",
  "A prática esportiva voltada ao lazer, à saúde e à participação de todos, sem foco principal em resultados, é chamada de:",
  ["Esporte de rendimento", "Esporte de participação", "Esporte profissional", "Esporte de alto risco"],
  1,
  "O esporte de participação prioriza o prazer, a inclusão e a saúde, e não a performance ou o resultado competitivo.",
  "ef-educacao-fisica-03")

q("ef-educacao-fisica",
  "Sobre os benefícios da atividade física regular, é correto afirmar que:",
  ["Aumenta o risco de doenças cardiovasculares.",
   "Melhora a disposição, o condicionamento e a saúde mental.",
   "Prejudica o crescimento em crianças.",
   "Deve ser feita apenas por atletas profissionais."],
  1,
  "A atividade física regular melhora o condicionamento físico, o humor, o sono e reduz o risco de várias doenças.",
  "ef-educacao-fisica-02")

# --- Inglês ----------------------------------------------------------------
q("ef-ingles",
  "Qual é o plural correto de \"child\"?",
  ["Childs", "Childrens", "Children", "Childes"],
  2,
  "\"Child\" tem plural irregular: child → children.",
  "ef-ingles-02")

q("ef-ingles",
  "Complete a frase: \"I ate ___ apple after lunch.\"",
  ["a", "an", "the a", "some an"],
  1,
  "Usa-se \"an\" antes de som de vogal: an apple.",
  "ef-ingles-03")

q("ef-ingles",
  "Complete: \"She ___ to school every day.\"",
  ["go", "goes", "going", "gone"],
  1,
  "No simple present, com he/she/it, o verbo recebe -s: she goes.",
  "ef-ingles-05")

q("ef-ingles",
  "Complete: \"I ___ to the beach yesterday.\"",
  ["go", "goed", "went", "gone"],
  2,
  "\"Yesterday\" indica passado. O passado de go é went.",
  "ef-ingles-05")

q("ef-ingles",
  "Em \"I can swim\", o verbo modal \"can\" expressa:",
  ["Obrigação", "Habilidade", "Permissão no passado", "Dúvida sobre o futuro"],
  1,
  "\"Can\" é usado para indicar habilidade ou capacidade: I can swim (Eu sei nadar).",
  "ef-ingles-06")

q("ef-ingles",
  "Qual é a resposta mais adequada para \"How are you?\"",
  ["I'm fine, thank you.", "My name is Ana.", "I am ten years old.", "It is a book."],
  0,
  "\"How are you?\" pergunta como a pessoa está; a resposta natural é \"I'm fine, thank you\".",
  "ef-ingles-01")

# --- História --------------------------------------------------------------
q("ef-historia",
  "O Dia da Consciência Negra, comemorado em 20 de novembro, homenageia:",
  ["Dom Pedro I", "Zumbi dos Palmares", "Tiradentes", "Getúlio Vargas"],
  1,
  "A data lembra a morte de Zumbi dos Palmares, líder do Quilombo dos Palmares e símbolo da resistência negra.",
  "ef-historia-03")

q("ef-historia",
  "A Conjuração Mineira (1789) teve como um de seus participantes mais conhecidos:",
  ["Tiradentes", "Marechal Deodoro", "Duque de Caxias", "Juscelino Kubitschek"],
  0,
  "Tiradentes foi um dos líderes da conspiração mineira contra a exploração portuguesa e se tornou símbolo da independência.",
  "ef-historia-04")

q("ef-historia",
  "A independência do Brasil foi proclamada em:",
  ["1808", "1822", "1888", "1889"],
  1,
  "Em 7 de setembro de 1822, Dom Pedro I proclamou a independência às margens do rio Ipiranga.",
  "ef-historia-05")

q("ef-historia",
  "A Lei Áurea, assinada em 1888 pela Princesa Isabel, determinou:",
  ["A abolição da escravidão no Brasil.",
   "A criação da CLT.",
   "A proclamação da República.",
   "A independência do Brasil."],
  0,
  "A Lei Áurea (13 de maio de 1888) aboliu formalmente a escravidão no Brasil.",
  "ef-historia-06")

q("ef-historia",
  "A Consolidação das Leis do Trabalho (CLT), criada em 1943, está ligada ao governo de:",
  ["Getúlio Vargas", "Juscelino Kubitschek", "João Goulart", "Castelo Branco"],
  0,
  "A CLT foi criada durante o Estado Novo, no governo de Getúlio Vargas, e organizou os direitos trabalhistas.",
  "ef-historia-09")

q("ef-historia",
  "O movimento \"Diretas Já\", no início dos anos 1980, defendia:",
  ["O voto direto para presidente da República.",
   "A volta da monarquia.",
   "A separação do Sudeste do Brasil.",
   "O fim das eleições no país."],
  0,
  "O movimento reuniu milhões de pessoas e pressionou pela eleição direta para presidente após os governos militares.",
  "ef-historia-12")

q("ef-historia",
  "A Constituição de 1988 é conhecida como \"Constituição Cidadã\" porque:",
  ["Ampliou direitos sociais e garantias fundamentais.",
   "Acabou com o voto feminino.",
   "Criou o período militar.",
   "Proibiu os sindicatos."],
  0,
  "Ela ampliou direitos civis, sociais e políticos, após o fim da ditadura militar.",
  "ef-historia-12")

q("ef-historia",
  "A Guerra de Canudos, no sertão da Bahia, foi liderada por:",
  ["Antônio Conselheiro", "Lampião", "Zumbi", "Padre Cícero"],
  0,
  "Antônio Conselheiro liderou a comunidade de Canudos, destruída pelo Exército em 1897.",
  "ef-historia-08")

# --- Geografia -------------------------------------------------------------
q("ef-geografia",
  "As linhas imaginárias que medem a distância em relação à Linha do Equador são chamadas de:",
  ["Meridianos", "Paralelos", "Trópicos", "Fusos horários"],
  1,
  "Os paralelos são linhas horizontais; a latitude é medida a partir da Linha do Equador.",
  "ef-geografia-04")

q("ef-geografia",
  "Qual é a diferença entre tempo e clima?",
  ["São exatamente a mesma coisa.",
   "Tempo é a condição momentânea; clima é o padrão médio de vários anos.",
   "Clima dura apenas um dia; tempo dura séculos.",
   "Tempo se refere ao espaço; clima, à população."],
  1,
  "Tempo atmosférico é o estado momentâneo da atmosfera. Clima é a média das condições ao longo de muitos anos.",
  "ef-geografia-06")

q("ef-geografia",
  "Qual é o maior oceano do planeta?",
  ["Atlântico", "Índico", "Pacífico", "Ártico"],
  2,
  "O Oceano Pacífico é o maior e mais profundo oceano da Terra.",
  "ef-geografia-03")

q("ef-geografia",
  "A camada de ozônio é importante porque:",
  ["Aumenta a quantidade de chuvas ácidas.",
   "Protege os seres vivos da radiação ultravioleta.",
   "Impede a entrada de oxigênio na atmosfera.",
   "Aquece diretamente o solo."],
  1,
  "O ozônio na estratosfera filtra parte da radiação ultravioleta do Sol, protegendo a vida.",
  "ef-ciencias-19")

q("ef-geografia",
  "O deslocamento de pessoas do campo para a cidade é chamado de:",
  ["Êxodo rural", "Migração de retorno", "Imigração", "Nomadismo"],
  0,
  "O êxodo rural é a saída da população do campo em direção às cidades, geralmente em busca de trabalho e serviços.",
  "ef-geografia-05")

q("ef-geografia",
  "Uma paisagem cultural é aquela que:",
  ["Nunca sofreu ação humana.",
   "Resulta da transformação do espaço pelas atividades humanas.",
   "Existe apenas no fundo do mar.",
   "É formada somente por elementos naturais."],
  1,
  "A paisagem cultural traz marcas da ação humana, como plantações, estradas, prédios e cidades.",
  "ef-geografia-01")

# --- Ciências --------------------------------------------------------------
q("ef-ciencias",
  "A fotossíntese é o processo em que as plantas:",
  ["Consomem oxigênio para produzir gás carbônico.",
   "Produzem glicose usando luz, água e gás carbônico.",
   "Transformam água em energia elétrica.",
   "Absorvem apenas sais minerais do solo."],
  1,
  "Na fotossíntese, a planta usa luz solar, água e gás carbônico para produzir glicose e liberar oxigênio.",
  "ef-ciencias-04")

q("ef-ciencias",
  "A menor unidade estrutural e funcional dos seres vivos é:",
  ["O órgão", "O tecido", "A célula", "O sistema"],
  2,
  "A célula é a menor unidade capaz de realizar funções vitais.",
  "ef-ciencias-10")

q("ef-ciencias",
  "Em uma cadeia alimentar, as plantas são classificadas como:",
  ["Consumidoras primárias", "Produtoras", "Decompositoras", "Predadoras"],
  1,
  "As plantas produzem seu próprio alimento pela fotossíntese; por isso são produtoras.",
  "ef-ciencias-09")

q("ef-ciencias",
  "A água pode ser encontrada nos estados:",
  ["Apenas sólido e líquido.", "Sólido, líquido e gasoso.", "Apenas gasoso.", "Líquido e plasmático."],
  1,
  "A água pode ser sólida (gelo), líquida ou gasosa (vapor).",
  "ef-ciencias-02")

q("ef-ciencias",
  "As vacinas funcionam principalmente:",
  ["Matando todos os vírus do corpo antes do contágio.",
   "Estimulando o sistema imunológico a produzir defesas.",
   "Substituindo a necessidade de higiene.",
   "Curando qualquer doença instantaneamente."],
  1,
  "A vacina apresenta ao corpo um antígeno inofensivo, estimulando a produção de anticorpos e memória imunológica.",
  "ef-ciencias-15")

q("ef-ciencias",
  "Qual sistema é responsável por levar oxigênio e nutrientes às células?",
  ["Digestório", "Circulatório", "Urinário", "Locomotor"],
  1,
  "O sistema circulatório, com o coração e os vasos sanguíneos, transporta sangue, oxigênio e nutrientes.",
  "ef-ciencias-12")

q("ef-ciencias",
  "O efeito estufa intensificado está relacionado principalmente:",
  ["À diminuição do gás carbônico na atmosfera.",
   "Ao aumento de gases como CO₂ e metano.",
   "Ao resfriamento global causado pela poluição.",
   "À destruição da camada de ozônio por vulcões."],
  1,
  "A emissão excessiva de gases do efeito estufa, como CO₂ e metano, aumenta a retenção de calor na atmosfera.",
  "ef-ciencias-19")

q("ef-ciencias",
  "Animais com coluna vertebral, como peixes, aves e mamíferos, são chamados de:",
  ["Invertebrados", "Vertebrados", "Artrópodes", "Anelídeos"],
  1,
  "Vertebrados possuem coluna vertebral e crânio. Invertebrados não possuem coluna vertebral.",
  "ef-ciencias-07")


# ===========================================================================
# ENSINO MÉDIO
# ===========================================================================

# --- Língua Portuguesa -----------------------------------------------------
q("em-portugues",
  "Em um anúncio publicitário que diz \"Compre já e transforme sua vida!\", predomina a função:",
  ["Referencial", "Conativa (apelativa)", "Metalinguística", "Fática"],
  1,
  "A função conativa busca convencer o receptor, usando verbos no imperativo e apelo direto (\"compre\").",
  "em-portugues-02")

q("em-portugues",
  "Assinale a frase em que a crase está empregada corretamente.",
  ["Vou a escola todos os dias.",
   "Vou à escola todos os dias.",
   "Vou à pé todos os dias.",
   "Vou à escola ontem."],
  1,
  "\"Vou à escola\" = vou a + a escola (substantivo feminino). Antes de verbo (a pé) não há crase.",
  "em-portugues-10")

q("em-portugues",
  "Qual frase apresenta colocação pronominal correta?",
  ["Não me diga isso.", "Não diga-me isso.", "Me diga não isso.", "Diga não me isso."],
  0,
  "Com palavra negativa (não), usa-se próclise: não me diga.",
  "em-portugues-08")

q("em-portugues",
  "Qual par de palavras é formado por homônimos homófonos?",
  ["Cela / sela", "Casa / casar", "Feliz / triste", "Alto / baixo"],
  0,
  "\"Cela\" (quarto pequeno) e \"sela\" (de selar) têm sons iguais, mas grafias e significados diferentes.",
  "em-portugues-12")

q("em-portugues",
  "Em \"Que ótimo serviço!\", dito após um atendimento demorado, há:",
  ["Eufemismo", "Ironia", "Hipérbole", "Pleonasmo"],
  1,
  "A ironia consiste em dizer o contrário do que se quer expressar, geralmente com tom crítico ou humorístico.",
  "em-portugues-13")

q("em-portugues",
  "Assinale a concordância verbal correta.",
  ["Haviam muitos alunos na sala.", "Havia muitos alunos na sala.", "Havia muitos aluno na sala.", "Haviam muitos aluno na sala."],
  1,
  "O verbo haver, no sentido de existir, é impessoal e fica no singular: havia muitos alunos.",
  "em-portugues-09")

# --- Literatura ------------------------------------------------------------
q("em-literatura",
  "As cantigas de amor, de amigo, de escárnio e de maldizer pertencem a qual período literário?",
  ["Trovadorismo", "Romantismo", "Realismo", "Modernismo"],
  0,
  "O Trovadorismo português (séculos XII a XV) produziu cantigas líricas e satíricas.",
  "em-literatura-02")

q("em-literatura",
  "Uma característica marcante do Barroco é:",
  ["A busca de equilíbrio e simplicidade absoluta.",
   "O conflito entre fé e razão, com dualidades e exageros.",
   "A valorização exclusiva da vida no campo.",
   "O uso de linguagem científica e objetiva."],
  1,
  "O Barroco expressa contradições (sagrado/profano, luz/sombra) com linguagem rebuscada e recursos visuais.",
  "em-literatura-04")

q("em-literatura",
  "O Arcadismo valoriza principalmente:",
  ["A vida simples no campo e o equilíbrio clássico.",
   "O horror e o sobrenatural.",
   "A velocidade e a tecnologia.",
   "A denúncia social urbana."],
  0,
  "O Arcadismo retoma ideais clássicos e o bucolismo, idealizando a vida campestre.",
  "em-literatura-04")

q("em-literatura",
  "O indianismo é uma característica de qual movimento literário brasileiro?",
  ["Romantismo", "Parnasianismo", "Simbolismo", "Naturalismo"],
  0,
  "O Romantismo brasileiro criou o herói nacional indígena, presente em obras como \"Iracema\" e \"O Guarani\".",
  "em-literatura-05")

q("em-literatura",
  "Machado de Assis é o principal nome de qual movimento no Brasil?",
  ["Realismo", "Trovadorismo", "Arcadismo", "Barroco"],
  0,
  "Machado de Assis inaugurou o Realismo brasileiro com \"Memórias Póstumas de Brás Cubas\" (1881).",
  "em-literatura-07")

q("em-literatura",
  "A Semana de Arte Moderna, marco do Modernismo brasileiro, ocorreu em:",
  ["1822", "1922", "1930", "1945"],
  1,
  "A Semana de Arte Moderna aconteceu em São Paulo, em fevereiro de 1922, propondo romper com modelos acadêmicos.",
  "em-literatura-09")

# --- Inglês ----------------------------------------------------------------
q("em-ingles",
  "Complete a pergunta: \"___ do you live?\"",
  ["What", "Where", "Who", "When"],
  1,
  "\"Where\" pergunta lugar: Where do you live? (Onde você mora?).",
  "em-ingles-01")

q("em-ingles",
  "Qual é o passado simples de \"go\"?",
  ["Goed", "Gone", "Went", "Going"],
  2,
  "\"Go\" é irregular: go → went → gone. No simple past usa-se \"went\".",
  "em-ingles-02")

q("em-ingles",
  "Qual é o comparativo de superioridade de \"good\"?",
  ["Gooder", "More good", "Better", "Best"],
  2,
  "\"Good\" tem comparativo irregular: good → better → the best.",
  "em-ingles-04")

q("em-ingles",
  "Complete: \"I ___ English for three years.\"",
  ["study", "studied", "have studied", "am studying"],
  2,
  "O present perfect (have studied) indica ação iniciada no passado e que continua ou tem relevância no presente.",
  "em-ingles-03")

q("em-ingles",
  "Em \"Maria's car is new\", o 's indica:",
  ["Plural", "Caso genitivo (posse)", "Verbo to be", "Passado"],
  1,
  "O caso genitivo ('s) indica posse: o carro de Maria.",
  "em-ingles-05")

# --- Espanhol --------------------------------------------------------------
q("em-espanhol",
  "Qual é o artigo definido correto para \"libros\"?",
  ["El", "La", "Los", "Las"],
  2,
  "\"Libros\" é masculino plural; o artigo definido correspondente é \"los\".",
  "em-espanhol-01")

q("em-espanhol",
  "Complete: \"Yo ___ estudiante.\"",
  ["soy", "estoy", "es", "son"],
  0,
  "O verbo \"ser\" é usado para identidade e profissão: yo soy estudiante.",
  "em-espanhol-05")

q("em-espanhol",
  "Como se diz \"Meu nome é Ana\" em espanhol?",
  ["Me llamo Ana", "Me nombre es Ana", "Yo llamo Ana", "Mi llamo Ana"],
  0,
  "\"Me llamo Ana\" é a forma usual de apresentar o nome.",
  "em-espanhol-01")

q("em-espanhol",
  "Qual é o plural de \"el árbol\"?",
  ["Los árbols", "Los árboles", "Las árboles", "Los arboles"],
  1,
  "Palavras terminadas em consoante geralmente formam plural com -es: el árbol → los árboles.",
  "em-espanhol-04")

q("em-espanhol",
  "Qual expressão é usada para perguntar \"Como você está?\"",
  ["¿Cómo estás?", "¿Cómo te llamas?", "¿Dónde vives?", "¿Qué hora es?"],
  0,
  "\"¿Cómo estás?\" pergunta o estado ou humor da pessoa.",
  "em-espanhol-01")

# --- Educação Física -------------------------------------------------------
q("em-educacao-fisica",
  "A prática regular de exercícios físicos contribui para:",
  ["Aumento do sedentarismo.",
   "Melhora da saúde cardiovascular e mental.",
   "Diminuição da massa muscular em todos os casos.",
   "Aumento do risco de hipertensão."],
  1,
  "Exercícios regulares fortalecem o coração, controlam o peso, melhoram o humor e reduzem doenças crônicas.",
  "em-educacao-fisica-01")

q("em-educacao-fisica",
  "A capoeira é reconhecida como:",
  ["Esporte individual de origem europeia.",
   "Patrimônio cultural afro-brasileiro que une luta, dança e música.",
   "Modalidade de natação.",
   "Dança clássica de salão."],
  1,
  "A capoeira nasceu entre africanos escravizados no Brasil e é patrimônio cultural imaterial.",
  "em-educacao-fisica-02")

q("em-educacao-fisica",
  "O uso de substâncias proibidas para melhorar o desempenho esportivo é chamado de:",
  ["Doping", "Aquecimento", "Alongamento", "Fair play"],
  0,
  "Doping é o uso de substâncias ou métodos proibidos, sendo considerado fraude e risco à saúde.",
  "em-educacao-fisica-01")

q("em-educacao-fisica",
  "A dança, na escola, deve ser trabalhada principalmente para:",
  ["Selecionar apenas os melhores bailarinos.",
   "Promover expressão corporal, cultura e inclusão.",
   "Substituir todas as outras práticas esportivas.",
   "Avaliar apenas a flexibilidade."],
  1,
  "A dança educativa valoriza a expressão, a criatividade, a cultura e a participação de todos.",
  "em-educacao-fisica-03")

# --- Arte ------------------------------------------------------------------
q("em-arte",
  "As pinturas rupestres da Pré-história eram feitas principalmente:",
  ["Com tinta a óleo industrial.",
   "Em paredes de cavernas, com pigmentos naturais.",
   "Em telas de computador.",
   "Com fotografias impressas."],
  1,
  "Povos pré-históricos pintavam em rochas e cavernas usando minerais e materiais naturais.",
  "em-arte-01")

q("em-arte",
  "A perspectiva renascentista é uma técnica que:",
  ["Cria a ilusão de profundidade em uma superfície plana.",
   "Elimina todas as linhas da pintura.",
   "Usa apenas cores primárias.",
   "Substitui o desenho pela fotografia."],
  0,
  "A perspectiva organiza o espaço com ponto de fuga, dando sensação de tridimensionalidade.",
  "em-arte-03")

q("em-arte",
  "Tarsila do Amaral é uma artista associada a qual movimento brasileiro?",
  ["Modernismo", "Barroco", "Trovadorismo", "Arcadismo"],
  0,
  "Tarsila do Amaral foi uma das principais artistas do Modernismo brasileiro, com obras como \"Abaporu\".",
  "em-arte-03")

q("em-arte",
  "Uma instalação artística contemporânea pode ser definida como:",
  ["Uma obra que ocupa o espaço e dialoga com o público.",
   "Apenas uma pintura em moldura.",
   "Um livro de receitas.",
   "Uma partitura musical do século XVI."],
  0,
  "A instalação usa o espaço e materiais variados, convidando o espectador a experimentar a obra.",
  "em-arte-04")

q("em-arte",
  "Na fotografia, a luz é importante porque:",
  ["Não interfere na imagem.",
   "Define sombras, contraste e atmosfera da foto.",
   "Serve apenas para carregar a bateria.",
   "Substitui o enquadramento."],
  1,
  "A luz determina a exposição, as sombras e a expressividade da fotografia.",
  "em-arte-06")

# --- Filosofia -------------------------------------------------------------
q("em-filosofia",
  "A maiêutica, método de perguntas e respostas para levar o interlocutor a descobrir o conhecimento, está associada a:",
  ["Sócrates", "Aristóteles", "Descartes", "Kant"],
  0,
  "Sócrates usava perguntas para revelar contradições e conduzir à reflexão; o método é chamado maiêutica.",
  "em-filosofia-01")

q("em-filosofia",
  "Para Platão, o mundo das ideias é:",
  ["O mundo sensível, captado pelos sentidos.",
   "A realidade inteligível, perfeita e eterna.",
   "Uma invenção dos sofistas.",
   "O mesmo que o mundo material."],
  1,
  "Platão defendia dois mundos: o sensível (aparências) e o inteligível (ideias), sendo este o verdadeiro conhecimento.",
  "em-filosofia-03")

q("em-filosofia",
  "O imperativo categórico, que orienta agir conforme uma máxima que possa ser universalizada, é de:",
  ["Kant", "Nietzsche", "Maquiavel", "Hobbes"],
  0,
  "Kant formulou o imperativo categórico como princípio racional da moral, independente de interesses particulares.",
  "em-filosofia-06")

q("em-filosofia",
  "A teoria do contrato social explica o Estado como resultado de:",
  ["Um acordo entre indivíduos para viver em sociedade.",
   "Uma ordem divina imutável.",
   "Uma imposição da natureza.",
   "Uma criação exclusiva da Igreja."],
  0,
  "Contratualistas como Hobbes, Locke e Rousseau explicam a sociedade política como um pacto entre indivíduos.",
  "em-filosofia-09")

q("em-filosofia",
  "O empirismo defende que o conhecimento tem origem principalmente:",
  ["Na experiência e nos sentidos.",
   "Em ideias inatas.",
   "Na Revelação religiosa.",
   "Na autoridade dos reis."],
  0,
  "Para empiristas como Locke e Hume, a experiência sensível é a base do conhecimento.",
  "em-filosofia-03")

q("em-filosofia",
  "A ética é o campo da filosofia que investiga:",
  ["As leis da física.",
   "Os valores, costumes e critérios do agir humano.",
   "A estrutura das células.",
   "A origem do universo."],
  1,
  "A ética reflete sobre o que é bom, justo e correto nas ações humanas.",
  "em-filosofia-06")

# --- Sociologia ------------------------------------------------------------
q("em-sociologia",
  "Para Émile Durkheim, os fatos sociais são:",
  ["Ações individuais livres e imprevisíveis.",
   "Maneiras de agir impostas pela sociedade, exteriores ao indivíduo.",
   "Apenas leis escritas.",
   "Fenômenos exclusivamente biológicos."],
  1,
  "Fatos sociais são exteriores, coercitivos e gerais; orientam a conduta dos indivíduos na sociedade.",
  "em-sociologia-01")

q("em-sociologia",
  "Max Weber propôs o conceito de ação social, que se refere a:",
  ["Todo comportamento reflexo.",
   "Condutas dotadas de sentido e orientadas a outras pessoas.",
   "Apenas ações econômicas.",
   "Leis naturais da sociedade."],
  1,
  "A ação social é uma conduta com significado, orientada pela ação de outros indivíduos.",
  "em-sociologia-01")

q("em-sociologia",
  "Para Karl Marx, a desigualdade social se explica principalmente pela:",
  ["Diferença genética entre as pessoas.",
   "Divisão da sociedade em classes e pela exploração do trabalho.",
   "Vontade divina.",
   "Falta de recursos naturais."],
  1,
  "Marx analisa a luta de classes e a exploração da força de trabalho como base das desigualdades no capitalismo.",
  "em-sociologia-02")

q("em-sociologia",
  "Cultura pode ser definida como:",
  ["Apenas conhecimento escolar.",
   "Conjunto de valores, crenças, costumes e práticas de um grupo.",
   "Somente obras de arte erudita.",
   "Algo que não muda nunca."],
  1,
  "Cultura envolve tudo o que é aprendido e compartilhado socialmente, incluindo hábitos, linguagem e valores.",
  "em-sociologia-03")

q("em-sociologia",
  "Cidadania está relacionada ao exercício de:",
  ["Direitos e deveres dentro de uma sociedade.",
   "Apenas obrigações fiscais.",
   "Privilégios de uma elite.",
   "Regras de uma empresa privada."],
  0,
  "Cidadania é a participação ativa na vida social e política, com direitos e deveres garantidos.",
  "em-sociologia-05")

# --- História --------------------------------------------------------------
q("em-historia",
  "A escrita cuneiforme foi desenvolvida na:",
  ["Mesopotâmia", "Grécia", "Roma", "Escandinávia"],
  0,
  "Os sumérios, na Mesopotâmia, criaram a escrita cuneiforme por volta de 3200 a.C.",
  "em-historia-01")

q("em-historia",
  "A democracia ateniense era:",
  ["Ampla, incluindo todos os habitantes.",
   "Restrita aos cidadãos homens livres, excluindo mulheres, escravizados e estrangeiros.",
   "Um regime monárquico.",
   "Baseada no voto secreto universal."],
  1,
  "A democracia de Atenas era direta, mas excluía mulheres, escravizados e metecos da participação política.",
  "em-historia-02")

q("em-historia",
  "Uma importante herança de Roma para o mundo ocidental é:",
  ["O direito romano.",
   "A impressão gráfica.",
   "A máquina a vapor.",
   "A internet."],
  0,
  "O direito romano influenciou os sistemas jurídicos ocidentais, com princípios como contratos e propriedade.",
  "em-historia-03")

q("em-historia",
  "No feudalismo europeu, os servos:",
  ["Eram proprietários das terras.",
   "Trabalhavam nas terras dos senhores em troca de proteção e uso da terra.",
   "Tinham plena liberdade para trocar de feudo.",
   "Eram os governantes locais."],
  1,
  "Os servos estavam ligados à terra e deviam obrigações aos senhores feudais, como a corveia.",
  "em-historia-05")

q("em-historia",
  "O Renascimento valorizou:",
  ["O teocentrismo medieval.",
   "O humanismo e a cultura greco-romana.",
   "A proibição da ciência.",
   "A economia agrária isolada."],
  1,
  "O Renascimento retomou a cultura clássica e colocou o ser humano no centro das reflexões.",
  "em-historia-07")

q("em-historia",
  "A Revolução Francesa teve início em:",
  ["1789", "1822", "1848", "1914"],
  0,
  "A queda da Bastilha, em 14 de julho de 1789, marca o início da Revolução Francesa.",
  "em-historia-10")

q("em-historia",
  "A Revolução Industrial iniciou-se na Inglaterra porque, entre outros fatores, havia:",
  ["Acumulação de capital, mão de obra e recursos naturais.",
   "Proibição do comércio exterior.",
   "Ausência de cidades.",
   "Fim da propriedade privada."],
  0,
  "A Inglaterra reunia capital, carvão, ferro, mão de obra e mercado, favorecendo a industrialização.",
  "em-historia-08")

q("em-historia",
  "A Guerra Fria foi marcada pela disputa entre:",
  ["Estados Unidos e União Soviética.",
   "Brasil e Argentina.",
   "Alemanha e Japão.",
   "China e Índia."],
  0,
  "Após a 2ª Guerra, EUA (capitalismo) e URSS (socialismo) disputaram influência política, econômica e militar.",
  "em-historia-14")

# --- Geografia -------------------------------------------------------------
q("em-geografia",
  "A globalização pode ser definida como:",
  ["O fechamento das economias nacionais.",
   "A intensificação das relações econômicas, culturais e políticas em escala mundial.",
   "O fim do comércio internacional.",
   "A redução das desigualdades entre países."],
  1,
  "A globalização amplia fluxos de capitais, mercadorias, informações e pessoas entre países.",
  "em-geografia-03")

q("em-geografia",
  "O BRICS é um bloco formado originalmente por:",
  ["Brasil, Rússia, Índia, China e África do Sul.",
   "Brasil, Argentina, Chile e México.",
   "Estados Unidos, Japão e Alemanha.",
   "França, Alemanha e Itália."],
  0,
  "O acrônimo BRICS reúne Brasil, Rússia, Índia, China e, desde 2010, África do Sul.",
  "em-geografia-01")

q("em-geografia",
  "O clima de uma região é determinado por fatores como:",
  ["Latitude, altitude, correntes marítimas e vegetação.",
   "Apenas a quantidade de habitantes.",
   "Somente a distância do oceano.",
   "Apenas a atividade econômica."],
  0,
  "Latitude, altitude, continentalidade, correntes marítimas e relevo influenciam o clima.",
  "em-geografia-08")

q("em-geografia",
  "A urbanização acelerada nos países em desenvolvimento costuma gerar:",
  ["Melhoria automática da infraestrutura.",
   "Crescimento de periferias e problemas de saneamento.",
   "Redução da população urbana.",
   "Fim das desigualdades sociais."],
  1,
  "Quando a urbanização ocorre sem planejamento, crescem favelas, periferias e déficits de serviços.",
  "em-geografia-09")

q("em-geografia",
  "Qual é uma fonte de energia renovável?",
  ["Petróleo", "Carvão mineral", "Energia solar", "Gás natural"],
  2,
  "A energia solar é renovável e tem baixa emissão de gases do efeito estufa durante a geração.",
  "em-geografia-06")

q("em-geografia",
  "O relevo brasileiro é caracterizado principalmente por:",
  ["Grandes cadeias montanhosas jovens.",
   "Planaltos, depressões e planícies.",
   "Apenas desertos.",
   "Vulcões ativos."],
  1,
  "O território brasileiro é formado sobretudo por planaltos, depressões e planícies, sem dobramentos modernos.",
  "em-geografia-08")

# --- Biologia --------------------------------------------------------------
q("em-biologia",
  "Células procariontes se diferenciam das eucariontes por:",
  ["Possuírem núcleo organizado.",
   "Não possuírem núcleo delimitado por membrana.",
   "Não possuírem membrana plasmática.",
   "Serem sempre multicelulares."],
  1,
  "Procariontes (bactérias) não têm núcleo delimitado; o material genético fica no citoplasma.",
  "em-biologia-01")

q("em-biologia",
  "A mitose é importante porque:",
  ["Produz gametas com metade dos cromossomos.",
   "Gera duas células-filhas geneticamente iguais à célula-mãe.",
   "Reduz o número de cromossomos pela metade.",
   "Ocorre apenas em bactérias."],
  1,
  "A mitose é a divisão celular que mantém o número de cromossomos e produz células geneticamente iguais.",
  "em-biologia-02")

q("em-biologia",
  "Na fotossíntese, a energia luminosa é convertida em energia química armazenada em:",
  ["Proteínas", "Glicose", "Ácidos nucleicos", "Lipídios saturados"],
  1,
  "A fotossíntese produz glicose, armazenando energia química a partir da luz solar.",
  "em-biologia-03")

q("em-biologia",
  "A Primeira Lei de Mendel afirma que:",
  ["Cada caráter é determinado por dois fatores que se separam na formação dos gametas.",
   "Todos os genes estão ligados no mesmo cromossomo.",
   "O ambiente não influencia os genes.",
   "Características adquiridas são sempre herdadas."],
  0,
  "A segregação dos fatores (alelos) na formação dos gametas é a base da Primeira Lei de Mendel.",
  "em-biologia-07")

q("em-biologia",
  "Em uma cadeia alimentar, os decompositores:",
  ["Produzem o próprio alimento.",
   "Reciclam a matéria orgânica, devolvendo nutrientes ao ambiente.",
   "São sempre animais herbívoros.",
   "Ocupam o primeiro nível trófico."],
  1,
  "Fungos e bactérias decompõem restos de seres vivos e devolvem nutrientes ao solo e à água.",
  "em-biologia-05")

q("em-biologia",
  "Os vírus são considerados acelulares porque:",
  ["Não possuem organização celular completa.",
   "Têm núcleo e mitocôndrias.",
   "São maiores que as células.",
   "Realizam fotossíntese."],
  0,
  "Vírus não têm células: são formados por material genético envolto por capsídeo proteico e, às vezes, envelope.",
  "em-biologia-12")

# --- Física ----------------------------------------------------------------
q("em-fisica",
  "Um carro percorre 120 km em 2 horas. Sua velocidade média é:",
  ["40 km/h", "60 km/h", "80 km/h", "120 km/h"],
  1,
  "v = Δs/Δt = 120/2 = 60 km/h.",
  "em-fisica-05")

q("em-fisica",
  "A Segunda Lei de Newton relaciona força, massa e aceleração por:",
  ["F = m · a", "E = m · c²", "P = m · g", "V = R · i"],
  0,
  "A resultante das forças é igual à massa vezes a aceleração: F = m·a.",
  "em-fisica-06")

q("em-fisica",
  "A energia associada ao movimento de um corpo é chamada de:",
  ["Energia potencial", "Energia cinética", "Energia térmica", "Energia elétrica"],
  1,
  "Energia cinética depende da massa e da velocidade: Ec = mv²/2.",
  "em-fisica-01")

q("em-fisica",
  "A Lei de Ohm é expressa por:",
  ["U = R · i", "F = m · a", "Q = m · c · ΔT", "v = λ · f"],
  0,
  "A tensão (U) é igual à resistência (R) multiplicada pela corrente (i).",
  "em-fisica-13")

q("em-fisica",
  "Ondas sonoras são exemplos de:",
  ["Ondas eletromagnéticas.",
   "Ondas mecânicas longitudinais.",
   "Ondas mecânicas transversais.",
   "Ondas de rádio."],
  1,
  "O som precisa de meio material e se propaga por compressões e rarefações: onda mecânica longitudinal.",
  "em-fisica-10")

q("em-fisica",
  "O calor é definido como:",
  ["A medida da temperatura de um corpo.",
   "Energia térmica em trânsito entre corpos com temperaturas diferentes.",
   "A quantidade de matéria de um corpo.",
   "A força que age sobre um corpo."],
  1,
  "Calor é energia térmica transferida espontaneamente do corpo mais quente para o mais frio.",
  "em-fisica-02")

# --- Química ---------------------------------------------------------------
q("em-quimica",
  "O número atômico de um elemento corresponde ao número de:",
  ["Nêutrons", "Prótons", "Elétrons na camada externa", "Massas"],
  1,
  "O número atômico (Z) é a quantidade de prótons no núcleo e define o elemento químico.",
  "em-quimica-02")

q("em-quimica",
  "Na tabela periódica, os elementos de uma mesma coluna (grupo) têm:",
  ["O mesmo número de nêutrons.",
   "Propriedades químicas semelhantes.",
   "Sempre o mesmo número de camadas.",
   "A mesma massa atômica."],
  1,
  "Elementos do mesmo grupo têm configuração da camada de valência semelhante e, por isso, propriedades parecidas.",
  "em-quimica-02")

q("em-quimica",
  "A ligação iônica ocorre geralmente entre:",
  ["Dois ametais.",
   "Um metal e um ametal, com transferência de elétrons.",
   "Dois gases nobres.",
   "Duas moléculas de água."],
  1,
  "Na ligação iônica há transferência de elétrons do metal para o ametal, formando íons.",
  "em-quimica-03")

q("em-quimica",
  "Um mol corresponde a aproximadamente:",
  ["6,02 × 10²³ partículas.", "1 partícula.", "100 partículas.", "1 milhão de partículas."],
  0,
  "O mol é a quantidade de matéria com 6,02 × 10²³ entidades (número de Avogadro).",
  "em-quimica-07")

q("em-quimica",
  "Uma solução com pH 3 é:",
  ["Ácida", "Neutra", "Básica", "Alcalina forte"],
  0,
  "pH abaixo de 7 indica meio ácido; pH 7 é neutro e acima de 7 é básico.",
  "em-quimica-08")

q("em-quimica",
  "O etanol (C₂H₅OH) pertence à função orgânica:",
  ["Álcool", "Ácido carboxílico", "Éster", "Amina"],
  0,
  "O etanol possui o grupo hidroxila (–OH) ligado a carbono saturado, característico dos álcoois.",
  "em-quimica-10")

# ===========================================================================
# QUESTÕES GERADAS DE MATEMÁTICA (cálculo automático)
# ===========================================================================

def _gen_math():
    # --- Fundamental: operações básicas ---
    additions = [(347, 286), (1258, 764), (48, 97), (2305, 1899)]
    for i, (a, b) in enumerate(additions):
        _auto("ef-matematica", f"Qual é o resultado de {a} + {b}?",
              a + b, [a + b + 10, a + b - 9, a * 2], f"Somando {a} e {b}, obtemos {a+b}.", 100 + i)

    subtractions = [(804, 357), (1500, 879), (1000, 246), (92, 47)]
    for i, (a, b) in enumerate(subtractions):
        _auto("ef-matematica", f"Qual é o resultado de {a} − {b}?",
              a - b, [a - b + 10, a - b - 7, a + b], f"{a} menos {b} é igual a {a-b}.", 110 + i)

    multiplications = [(24, 13), (36, 15), (125, 8), (47, 21)]
    for i, (a, b) in enumerate(multiplications):
        _auto("ef-matematica", f"Qual é o resultado de {a} × {b}?",
              a * b, [a * b + 12, a * b - 15, a + b], f"{a} × {b} = {a*b}.", 120 + i)

    divisions = [(144, 12), (225, 15), (360, 8), (132, 11)]
    for i, (a, b) in enumerate(divisions):
        _auto("ef-matematica", f"Qual é o resultado de {a} ÷ {b}?",
              a // b, [a // b + 2, a // b - 1, a // b + 5], f"{a} ÷ {b} = {a//b}, pois {b} × {a//b} = {a}.", 130 + i)

    # --- Frações ---
    fracs = [(1, 2, 1, 4), (2, 3, 1, 6), (3, 4, 1, 8), (1, 5, 2, 5)]
    for i, (n1, d1, n2, d2) in enumerate(fracs):
        f = Fraction(n1, d1) + Fraction(n2, d2)
        mmc = math.lcm(d1, d2)
        ex = f"{n1}/{d1} + {n2}/{d2} = {int(n1*(mmc/d1))}/{mmc} + {int(n2*(mmc/d2))}/{mmc} = {_br(f)}."
        _auto("ef-matematica", f"Qual é o resultado de {n1}/{d1} + {n2}/{d2}?", _br(f),
              [_br(Fraction(n1+n2, d1+d2)), _br(f + 1), _br(f - Fraction(1, 2))], ex, 140 + i)

    # --- Porcentagem ---
    percs = [(20, 150), (15, 200), (30, 90), (25, 240), (10, 350)]
    for i, (p, v) in enumerate(percs):
        _auto("ef-matematica", f"Quanto é {p}% de {v}?",
              v * p / 100, [v * p / 100 + 10, v * p / 100 - 5, v / p if p else 0],
              f"{p}% de {v} = {p}/100 × {v} = {_br(v*p/100)}.", 150 + i)

    # --- Equações do 1º grau ---
    eqs = [(2, 5, 17), (3, 7, 22), (5, 10, 40), (4, 2, 30)]
    for i, (a, b, c) in enumerate(eqs):
        x = Fraction(c - b, a)
        _auto("ef-matematica", f"Se {a}x + {b} = {c}, qual é o valor de x?",
              x, [x + 1, x - 1, x + 2],
              f"{a}x = {c} − {b} = {c-b}; logo x = {c-b}/{a} = {_br(x)}.", 160 + i)

    # --- MMC ---
    mmcs = [(12, 18), (8, 20), (15, 25), (6, 9)]
    for i, (a, b) in enumerate(mmcs):
        m = math.lcm(a, b)
        _auto("ef-matematica", f"Qual é o MMC entre {a} e {b}?",
              m, [m * 2, a * b, m // 2], f"O menor múltiplo comum entre {a} e {b} é {m}.", 170 + i)

    # --- Área e perímetro ---
    areas = [(8, 5, "retângulo"), (12, 4, "retângulo"), (7, 6, "retângulo")]
    for i, (b, h, nome) in enumerate(areas):
        _auto("ef-matematica", f"Qual é a área de um {nome} com base {b} cm e altura {h} cm?",
              b * h, [2 * (b + h), b + h, b * h + 10],
              f"Área do retângulo = base × altura = {b} × {h} = {b*h} cm².", 180 + i)

    # --- Média ---
    medias = [([7, 8, 9, 8], "7, 8, 9 e 8"), ([5, 6, 7, 10], "5, 6, 7 e 10"), ([8, 8, 6, 10], "8, 8, 6 e 10")]
    for i, (vals, txt) in enumerate(medias):
        m = Fraction(sum(vals), len(vals))
        _auto("ef-matematica", f"Qual é a média aritmética das notas {txt}?",
              m, [m + 1, m - 1, max(vals)],
              f"Soma = {sum(vals)}; média = {sum(vals)} ÷ {len(vals)} = {_br(m)}.", 190 + i)

    # --- Probabilidade simples ---
    _auto("ef-matematica", "Ao lançar um dado comum de seis faces, qual é a probabilidade de sair um número par?",
          "1/2", ["1/6", "1/3", "2/3"],
          "Há 3 resultados pares (2, 4, 6) entre 6 possíveis: 3/6 = 1/2.", 200)
    _auto("ef-matematica", "Em uma urna há 5 bolas vermelhas e 5 azuis. Qual é a probabilidade de retirar uma bola vermelha?",
          "1/2", ["1/5", "2/5", "3/5"],
          "São 5 bolas vermelhas em 10 no total: 5/10 = 1/2.", 201)

    # --- Médio: função do 1º grau ---
    funcoes = [(1, 2, 3), (2, -1, 4), (-1, 5, 2), (3, 2, 1)]
    for i, (a, b, x) in enumerate(funcoes):
        _auto("em-matematica", f"Se f(x) = {a}x + {b}, qual é o valor de f({x})?",
              a * x + b, [a * x - b, a + b + x, (a + b) * x],
              f"f({x}) = {a}·({x}) + ({b}) = {a*x} + ({b}) = {a*x+b}.", 300 + i)

    # --- PA ---
    pas = [(3, 4, 10), (5, 3, 12), (2, 5, 8), (10, -2, 7)]
    for i, (a1, r, n) in enumerate(pas):
        an = a1 + (n - 1) * r
        _auto("em-matematica", f"Em uma PA com a₁ = {a1} e razão r = {r}, qual é o {n}º termo?",
              an, [an + r, an - r, a1 + n * r],
              f"aₙ = a₁ + (n−1)r = {a1} + ({n}−1)·({r}) = {an}.", 310 + i)

    # --- PG ---
    pgs = [(2, 3, 5), (1, 2, 6), (3, 2, 4), (5, 3, 3)]
    for i, (a1, q_, n) in enumerate(pgs):
        an = a1 * q_ ** (n - 1)
        _auto("em-matematica", f"Em uma PG com a₁ = {a1} e razão q = {q_}, qual é o {n}º termo?",
              an, [an * q_, an // q_ if an % q_ == 0 else an + q_, a1 * q_ ** n],
              f"aₙ = a₁·qⁿ⁻¹ = {a1}·{q_}^{n-1} = {an}.", 320 + i)

    # --- Logaritmos ---
    logs = [(2, 8), (3, 81), (10, 1000), (5, 125)]
    for i, (b, x) in enumerate(logs):
        r = round(math.log(x, b))
        _auto("em-matematica", f"Qual é o valor de log_{b}({x})?",
              r, [r + 1, r - 1, x // b],
              f"log_{b}({x}) = {r}, pois {b}^{r} = {x}.", 330 + i)

    # --- Combinatória ---
    combs = [(5, "equipes de 2"), (6, "equipes de 2"), (7, "equipes de 3"), (4, "equipes de 2")]
    for i, (n, txt) in enumerate(combs):
        k = 3 if n == 7 else 2
        c = math.comb(n, k)
        _auto("em-matematica", f"De quantas maneiras podemos escolher {txt} entre {n} pessoas?",
              c, [n * k, c + n, math.perm(n, k)],
              f"C({n},{k}) = {n}!/({k}!·({n}-{k})!) = {c}.", 340 + i)

    # --- Probabilidade médio ---
    _auto("em-matematica", "Em uma urna com 4 bolas brancas e 6 pretas, qual é a probabilidade de sair uma bola branca?",
          "2/5", ["1/2", "3/5", "2/3"],
          "São 4 brancas em 10 bolas: 4/10 = 2/5.", 350)
    _auto("em-matematica", "Lançando dois dados, qual é a probabilidade de a soma ser 7?",
          "1/6", ["1/12", "1/9", "1/3"],
          "Há 6 combinações favoráveis em 36 possíveis: 6/36 = 1/6.", 351)

    # --- Equação do 2º grau ---
    quads = [(1, -5, 6), (1, -7, 12), (1, 2, 1), (1, -3, 2)]
    for i, (a, b, c) in enumerate(quads):
        delta = b * b - 4 * a * c
        x1 = (-b + math.sqrt(delta)) / (2 * a)
        _auto("em-matematica", f"Quais são as raízes da equação x² {b:+d}x {c:+d} = 0?",
              f"{int(x1)} e {int((-b - math.sqrt(delta))/(2*a))}",
              [f"{int(x1)+1} e {int((-b - math.sqrt(delta))/(2*a))+1}",
               f"{-int(x1)} e {-int((-b - math.sqrt(delta))/(2*a))}",
               f"0 e {int(x1)}"],
              f"Δ = ({b})² − 4·1·({c}) = {delta}; as raízes são {_br(x1)} e {_br((-b-math.sqrt(delta))/(2*a))}.", 360 + i)

    # --- Volumes ---
    vols = [(4, 3, 2), (5, 5, 2), (10, 2, 3)]
    for i, (c, l, h) in enumerate(vols):
        _auto("em-matematica", f"Qual é o volume de um bloco retangular com {c} cm, {l} cm e {h} cm?",
              c * l * h, [c + l + h, 2 * (c * l + c * h + l * h), c * l * h + 10],
              f"Volume = comprimento × largura × altura = {c}·{l}·{h} = {c*l*h} cm³.", 370 + i)

    # --- Geometria plana: área do triângulo ---
    tris = [(8, 6), (10, 5), (12, 7)]
    for i, (b, h) in enumerate(tris):
        area = Fraction(b * h, 2)
        _auto("em-matematica", f"Qual é a área de um triângulo com base {b} cm e altura {h} cm?",
              area, [b * h, b + h, area + 10],
              f"Área do triângulo = (base × altura)/2 = ({b} × {h})/2 = {_br(area)} cm².", 380 + i)


_gen_math()

# Validação básica na importação.
for item in QUESTIONS:
    assert len(item["options"]) == 4, item
    assert item["answer"] in range(4), item
