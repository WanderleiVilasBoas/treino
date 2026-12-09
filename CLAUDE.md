# Apps de treino do Wanderlei Vilas Boas (CREF MG-053227)

Leia este arquivo inteiro antes de mexer em qualquer coisa. Vale para qualquer agente ou pessoa.

## O que é

Dois apps de página única, publicados pelo GitHub Pages deste repositório:

| Arquivo publicado | O que é | Quem usa |
|---|---|---|
| `index.html` | App do aluno (PWA): treino do dia, cargas, progresso, avaliações, dieta, fotos | Alunos |
| `treinador.html` | App do treinador: alunos, planos periodizados, avaliações, dietas, frequência, financeiro, relatórios | Só o Wanderlei |

`sw.js` deixa os apps abrirem offline. `versao.json` avisa os apps que há versão nova. `midia/` guarda os vídeos dos exercícios.

**Nunca edite `index.html` nem `treinador.html` direto.** Eles são gerados a partir dos fontes em `dev/` (veja "Como publicar").

## Fontes (pasta `dev/`)

- `dev/app-aluno.src.html`: fonte do app do aluno. `mk_aluno.py` troca `__LOGO__` pelo logo.
- `dev/gerador-treino.html`: fonte do app do treinador. `mk.py` embute logo e timbrado e ajusta trechos.
- `dev/deploy.sh`: monta, testa e publica.
- `dev/smoke.sh` + `dev/smoke.js` + `dev/mock.py`: teste rápido com um Supabase simulado.
- `dev/chk_syntax.py`: confere a sintaxe de todos os `<script>`.
- `dev/supabase-config.sql`: tabelas e regras do banco (referência).
- `dev/BASE.md`: regras de treino e nutrição extraídas dos livros do Wanderlei. **Leia antes de mexer no montador de treino ou na dieta.**

Os scripts usam os caminhos do ambiente de trabalho original (`/home/claude/...`, `/mnt/user-data/outputs/...`). Num ambiente novo, recrie essa estrutura a partir de `dev/` antes de rodar.

## Banco (Supabase, projeto `cgaywmsyezaijnjifaaq`)

- Tabela `docs` (owner, id, data, updated_at): dados do treinador. Cada chave `gt_*` fica em pedaços `c_<chave>_<n>` com `{s: texto JSON}` e um metadado `m_<chave>` com `{n,t}`. Ao mudar dados pelo SQL, atualize `m_<chave>.t` com o horário atual em ms, senão o app não percebe.
- Chaves: `gt_alunos`, `gt_planos`, `gt_aval`, `gt_cargas`, `gt_anam`, `gt_acesso`, `gt_banco`, `gt_dieta`, `gt_ck`, `gt_freq`.
- `gt_banco`: `ed` guarda ajustes (vídeo `mv`, foto etc.) **só dos exercícios que vêm no app**. Exercícios criados pelo Wanderlei ficam em `add`, e o ajuste vai **dentro do próprio item de `add`**: um `ed` com o nome deles é ignorado.
- Renomear exercício: troque o nome em `gt_planos`, nas chaves `mi|w|nome` de `gt_cargas` e nos `ex` de `gt_freq`, e acrescente `nome antigo → novo` em `EXREN` nos dois apps (converte o que o aluno ainda tem guardado com o nome antigo). Antes, confira se algum aluno usa os dois nomes na mesma fase: aí são exercícios diferentes.
- `pub`: plano publicado de cada aluno, **criptografado no navegador** com a senha do aluno (PBKDF2, 200 mil rodadas). `tk` guarda só o hash do código de acesso.
- `prog` / `estado`: progresso que o aluno envia. `fotos`: fotos de evolução. `erros`: falhas capturadas nos apps (aparecem na tela inicial do treinador).
- Funções públicas `aluno_*` e `log_erro`: o aluno não tem conta, então elas exigem o código de acesso, exceto `aluno_get`, que só devolve o texto criptografado.
- RLS ligado em todas as tabelas, e cada registro só é visível ao dono. Cadastro de novos usuários bloqueado por gatilho.

## Regras

1. **Nunca apague dados de aluno** (treinos, cargas, avaliações, fotos) sem o Wanderlei pedir explicitamente. Na dúvida, marque como inativo (`st:'e'`).
2. **Nunca digite senhas** do Wanderlei ou dos alunos em telas de login. Ele não compartilha login nem senha.
3. Dados de saúde dos alunos (LGPD) **não vão para serviços de terceiros**: nada de Sentry, Datadog e similares. Erros vão para a tabela `erros` do próprio Supabase.
4. **Sempre publique com `dev/deploy.sh`.** Ele confere a sintaxe e roda o teste dos dois apps, e cancela a publicação se algo falhar.
5. Mudança visual: mostre imagens ao Wanderlei **antes** de publicar.
6. Textos da interface em português do Brasil, simples e diretos.
7. Respeite `prefers-reduced-motion` em toda animação nova.
8. Commits terminam com as linhas de coautoria pedidas pela sessão.

## Como publicar

```bash
./deploy.sh "descrição curta da mudança"
```

O script:
1. monta os dois apps;
2. confere a sintaxe;
3. roda o teste rápido;
4. carimba a versão;
5. copia para este repositório, atualiza `dev/` e faz o push.

Os apps detectam a versão nova sozinhos pelo `versao.json`.
