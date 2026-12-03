-- Revisão de 03/12/2026: quem pagou e não entrou no app recebe lembrete por e-mail (função 'emails').
-- 0 = nenhum lembrete, 1 = mandou o 1º (2 h depois), 2 = mandou o 2º (3 dias depois).
alter table public.pagamentos add column if not exists lembrete_entrar smallint not null default 0;
-- pagamentos antigos não recebem lembrete automático (os 2 casos de 22/11 e 29/11 só com ok do Rafael)
update public.pagamentos set lembrete_entrar = 2 where criado_em < '2026-12-03 14:00+00';
