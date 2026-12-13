# CESEC Estudos

Plataforma web local de estudos para o conteúdo programático do **CESEC**, com:

- **2 trilhas:** Ensino Fundamental (98 tópicos) e Ensino Médio (155 tópicos)
- **253 tópicos** organizados por área, disciplina e assunto
- **Vídeo-aula real do YouTube** para cada tópico (verificada via oEmbed) ou link de busca otimizada quando não há vídeo validado
- **1.181 questões comentadas**, com pelo menos 50 questões diferentes por disciplina
- **Simulado misto** por área de conhecimento, sem repetir questão na mesma prova
- **Revisão inteligente**: questões erradas e marcadas voltam a aparecer primeiro
- **Dashboard** com progresso geral, por disciplina, contadores, taxa de acerto, sequência de dias e “continuar de onde parei”
- **Login simples** com progresso salvo no servidor (Postgres), acessível de qualquer aparelho
- Interface **responsiva** para computador e celular

---

## 1. Como abrir (jeito mais fácil)

Na pasta `cesec-estudos`, dê **dois cliques** em:

```text
INICIAR.bat
```

Na primeira vez ele pode demorar alguns minutos porque instala as dependências. Depois, o navegador abre sozinho.

**Links:**

- No computador: **http://localhost:8010**
- No celular (mesma rede Wi-Fi): **http://192.168.0.115:8010**

> O IP pode mudar se o roteador reiniciar. O `INICIAR.bat` mostra o IP atual ao iniciar. Se o celular não abrir, veja a seção “Celular não abre” mais abaixo.

### Conta de teste já criada

```text
E-mail: aluna@cesec.local
Senha:  estudar123
```

Você também pode criar a sua própria conta em **/registrar**. Localmente o progresso fica no arquivo `cesec.db`; no site publicado, fica no Postgres do servidor.

---

## 2. Como usar

1. Escolha a trilha **Fundamental** ou **Médio** no topo do painel.
2. Clique em uma disciplina e depois em um tópico.
3. **Passo 1:** assista à videoaula.
4. **Passo 2:** clique em **“Marcar vídeo como concluído”**.
5. **Passo 3:** responda as questões. Cada resposta mostra na hora se acertou, qual era a correta e o porquê.
6. Clique em **“Concluir tópico”** para atualizar o progresso.
7. Use **Simulados** para misturar questões da área ou fazer o simulado geral.
8. Use **Revisão** para responder de novo o que você errou ou marcou com “☆ Revisar depois”.

Os simulados e treinos priorizam questões que você ainda não respondeu; depois entram as erradas/marcadas e, por último, as que você já acertou. Uma questão nunca se repete dentro da mesma prova.

---

## 3. Rodar manualmente (se precisar)

No PowerShell, dentro da pasta `cesec-estudos`:

```powershell
# criar o ambiente Python (só na primeira vez)
py -m venv .venv

# instalar as dependências
.\.venv\Scripts\python -m pip install -r requirements.txt

# criar/atualizar o banco e as questões
.\.venv\Scripts\python scripts\seed.py

# iniciar o servidor
.\.venv\Scripts\python -m uvicorn app.main:app --host 0.0.0.0 --port 8010
```

Para parar o servidor: aperte **Ctrl + C** na janela do terminal.

---

## 4. Celular não abre?

1. Confirme que o computador e o celular estão **na mesma rede Wi-Fi**.
2. Descubra o IP atual do computador:

```powershell
Get-NetIPAddress -AddressFamily IPv4 |
  Where-Object { $_.InterfaceAlias -notmatch 'Loopback' -and $_.IPAddress -notlike '169.254*' } |
  Select-Object InterfaceAlias, IPAddress
```

3. No celular, abra `http://SEU-IP:8010` (ex.: `http://192.168.0.115:8010`).
4. Se ainda não abrir, o Firewall do Windows pode estar bloqueando. Ao iniciar, aceite a permissão para **Redes privadas**. Se não aparecer o aviso, abra o PowerShell **como administrador** e rode:

```powershell
New-NetFirewallRule -DisplayName "CESEC Estudos 8010" -Direction Inbound -Protocol TCP -LocalPort 8010 -Action Allow -Profile Private
```

5. Para “instalar” como app no celular: no navegador, use **Adicionar à tela inicial**.

---

## 5. Banco de questões

O conteúdo fica em `data/questions_bank.json` (1.181 questões, pelo menos 50 por disciplina). O arquivo é gerado a partir dos arquivos por disciplina em `data/bank/<disciplina>.json`.

Para conferir e regerar o banco:

```powershell
# valida cada disciplina (duplicatas, encoding, tópicos e gabarito)
.\.venv\Scripts\python scripts\validate_questions.py

# junta as disciplinas, remove repetidas e confere o mínimo de 50
.\.venv\Scripts\python scripts\merge_questions.py

# testa banco, sorteio, simulados, treinos e revisão
.\.venv\Scripts\python scripts\test_bank.py

# testa as páginas e APIs com login
.\.venv\Scripts\python scripts\test_web.py
```

Para incluir questões novas, edite o arquivo da disciplina em `data/bank/` (ou crie um JSON avulso no mesmo formato) e rode o merge. Formato de cada questão:

```json
{
  "subject_slug": "ef-portugues",
  "topic_slug": "ef-portugues-13",
  "prompt": "Pergunta aqui?",
  "options": ["Alternativa A", "Alternativa B", "Alternativa C", "Alternativa D"],
  "answer": 0,
  "explanation": "Explicação curta do porquê.",
  "source": "Banco SESEC 2026"
}
```

- `answer` é o **índice** da alternativa correta: `0` = A, `1` = B, `2` = C, `3` = D.
- O merge remove questões idênticas e muito parecidas.
- Também existe a rota `POST /api/questions/import` (exige login), que recebe `{"questions": [...]}` e devolve quantas foram adicionadas/ignoradas.
- Os slugs das disciplinas e tópicos estão em `app/curriculum.py` (ex.: `ef-matematica`, `em-biologia`).

---

## 6. Vídeos do YouTube

O arquivo `data/videos.json` guarda os vídeos validados. O app **nunca inventa IDs**: se um tópico não tem vídeo validado, ele mostra um **link de busca otimizada** no YouTube.

Estado atual: **252 dos 253 tópicos** com vídeo real validado (o tópico “Povos indígenas, africanos e Consciência Negra” usa busca otimizada).

Para buscar/atualizar vídeos reais:

```powershell
# testar com poucos tópicos
.\.venv\Scripts\python scripts\fetch_videos.py --limit 10

# buscar para todos os tópicos que ainda não têm vídeo
.\.venv\Scripts\python scripts\fetch_videos.py --workers 3

# refazer um tópico específico
.\.venv\Scripts\python scripts\fetch_videos.py --only ef-portugues-04 --redo

# somente uma trilha
.\.venv\Scripts\python scripts\fetch_videos.py --track em --workers 3
```

O script usa a busca pública do YouTube via `yt-dlp`, prefere canais educacionais brasileiros, aceita aulas de 4 a 25 minutos e **valida cada vídeo pelo oEmbed** antes de salvar. Depois de rodar, reinicie o servidor para carregar os vídeos novos.

---

## 7. Estrutura do projeto

```text
cesec-estudos/
├── INICIAR.bat              # inicia tudo com dois cliques
├── requirements.txt
├── cesec.db                 # banco SQLite (criado automaticamente)
├── app/
│   ├── main.py              # rotas e API
│   ├── curriculum.py        # 253 tópicos do edital
│   ├── questions_data.py    # carrega data/questions_bank.json
│   ├── models.py            # tabelas do banco
│   ├── services.py          # progresso, sorteio, revisão, estatísticas
│   ├── static/              # CSS e JavaScript
│   └── templates/           # páginas HTML
├── scripts/
│   ├── seed.py              # cria/atualiza banco local
│   ├── seed_production.py   # popula o Postgres de produção
│   ├── add_questions.py     # importa questões avulsas
│   ├── validate_questions.py# valida cada disciplina
│   ├── merge_questions.py   # junta e remove duplicatas
│   ├── test_bank.py         # testa banco e sorteio
│   ├── test_web.py          # testa páginas e APIs
│   └── fetch_videos.py      # busca e valida vídeos reais
└── data/
    ├── questions_bank.json  # banco final usado pelo app
    ├── bank/                # questões por disciplina
    └── videos.json          # vídeos validados
```

---

## 8. Resetar o progresso

Para apagar **somente o progresso e as respostas** (mantendo usuários e questões), rode:

```powershell
.\.venv\Scripts\python scripts\reset_progress.py
```

Para começar absolutamente do zero, pare o servidor, apague `cesec.db` e rode `scripts\seed.py` novamente.

---

## 9. Observações de segurança

- Localmente os dados ficam no arquivo `cesec.db`; no site publicado, no Postgres configurado em `DATABASE_URL`.
- A chave de sessão fica em `.env` (não envie esse arquivo para ninguém).
- Para uso fora de casa, não exponha esta porta diretamente na internet. Prefira um serviço como Tailscale ou Cloudflare Tunnel.
- A conta de demonstração serve para testar. Para uso real, crie uma conta própria em **/registrar**.
