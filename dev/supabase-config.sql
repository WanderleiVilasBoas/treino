-- Gerador de treino + App do aluno: tabelas e regras de segurança
-- Cole tudo no Supabase em SQL Editor > New query e clique em Run.
-- Pode rodar de novo sem problema: ele não apaga dados.

-- 1) Seus dados (alunos, treinos, avaliações, cargas, frequência...). Só você lê e grava.
create table if not exists public.docs (
  owner uuid not null default auth.uid() references auth.users(id) on delete cascade,
  id text not null,
  data jsonb not null,
  updated_at timestamptz not null default now(),
  primary key (owner, id)
);
alter table public.docs enable row level security;
drop policy if exists "docs do dono" on public.docs;
create policy "docs do dono" on public.docs for all to authenticated
  using (owner = auth.uid()) with check (owner = auth.uid());

-- 2) Treinos publicados para os alunos (criptografados com a senha de cada aluno).
create table if not exists public.pub (
  k text primary key,
  owner uuid not null default auth.uid() references auth.users(id) on delete cascade,
  d text not null,
  tk text not null,
  t bigint
);
alter table public.pub enable row level security;
drop policy if exists "pub do dono" on public.pub;
create policy "pub do dono" on public.pub for all to authenticated
  using (owner = auth.uid()) with check (owner = auth.uid());

-- 3) Progresso enviado pelos alunos (cargas, treinos feitos, feedbacks). Só você lê e apaga.
create table if not exists public.prog (
  k text primary key,
  owner uuid not null references auth.users(id) on delete cascade,
  id uuid not null default gen_random_uuid(),
  c text not null,
  created_at timestamptz not null default now()
);
alter table public.prog enable row level security;
drop policy if exists "prog ler" on public.prog;
drop policy if exists "prog apagar" on public.prog;
create policy "prog ler" on public.prog for select to authenticated using (owner = auth.uid());
create policy "prog apagar" on public.prog for delete to authenticated using (owner = auth.uid());

revoke all on public.docs, public.pub, public.prog from anon;
grant select, insert, update, delete on public.docs, public.pub to authenticated;
grant select, delete on public.prog to authenticated;

-- 4) O app do aluno só consegue: buscar o próprio treino criptografado e enviar o próprio progresso.
create or replace function public.aluno_get(p_k text) returns text
language sql stable security definer set search_path = public as $$
  select d from public.pub where k = p_k
$$;

create or replace function public.aluno_send(p_k text, p_tk text, p_c text) returns boolean
language plpgsql security definer set search_path = public as $$
declare o uuid;
begin
  if p_c is null or length(p_c) > 400000 or p_c not like 'GP1.%' then
    raise exception 'codigo invalido';
  end if;
  select owner into o from public.pub
   where k = p_k and tk = encode(sha256(convert_to(coalesce(p_tk, ''), 'UTF8')), 'hex');
  if o is null then
    raise exception 'acesso invalido';
  end if;
  insert into public.prog (k, owner, c) values (p_k, o, p_c)
  on conflict (k) do update set c = excluded.c, owner = excluded.owner,
    id = gen_random_uuid(), created_at = now();
  return true;
end $$;

revoke all on function public.aluno_get(text) from public;
revoke all on function public.aluno_send(text, text, text) from public;
grant execute on function public.aluno_get(text) to anon, authenticated;
grant execute on function public.aluno_send(text, text, text) to anon, authenticated;

-- 7) Registro de erros dos apps (12/2026). Só o dono lê e apaga; os apps gravam pela função log_erro.
create table if not exists public.erros(id bigserial primary key,created_at timestamptz not null default now(),owner uuid not null,app text not null,k text,ver text,msg text not null,src text,ua text,n int not null default 1);
alter table public.erros enable row level security;
-- (políticas "dono le erros"/"dono apaga erros" e a função public.log_erro: veja a migração registro_de_erros no Supabase)
