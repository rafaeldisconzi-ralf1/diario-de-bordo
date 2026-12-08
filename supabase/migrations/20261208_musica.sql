-- Música personalizada para caminhoneiro (funil /musica). Copiado da estrutura do Heartnote.
-- Rodar no SQL Editor do projeto diario-de-bordo. Não mexe em nenhuma tabela do app.

create table if not exists public.musicas (
  id uuid primary key default gen_random_uuid(),
  criado_em timestamptz not null default now(),
  quiz jsonb not null,                       -- respostas do quiz (para quem, nome, história, estilo, voz, clima, e-mail)
  status text not null default 'escrevendo', -- escrevendo -> gerando -> finalizando -> pronta | fila (deu problema, Rafael resolve)
  progresso int not null default 0,
  etapa text,
  titulo text,
  letra text,
  previa_url text,                           -- só os primeiros 60 s
  completa_url text,                         -- link secreto (nome aleatório); só vai por e-mail depois do pagamento
  fal_status_url text,
  fal_result_url text,
  meta jsonb not null default '{}'::jsonb,
  erro text,
  mp_id text,                                -- último pagamento do Mercado Pago
  valor numeric(10,2),
  pago_em timestamptz,
  entregue_em timestamptz                    -- quando o e-mail com a música completa saiu
);
create index if not exists musicas_criado on public.musicas (criado_em desc);
create index if not exists musicas_status on public.musicas (status);

-- Só o servidor (service role) lê e escreve. O navegador fala só com a função "musica".
alter table public.musicas enable row level security;
revoke all on public.musicas from anon, authenticated;

-- Arquivos de áudio (público para tocar; o nome da música completa é aleatório e só vai por e-mail)
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('musicas', 'musicas', true, 20971520, array['audio/mpeg','audio/wav','audio/flac'])
on conflict (id) do nothing;
