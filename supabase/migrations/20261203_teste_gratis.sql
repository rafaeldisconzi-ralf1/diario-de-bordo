-- Teste grátis de 7 dias (decisão do Rafael em 03/12/2026). A IA continua só para quem pagou (função 'ia').
-- 1) Conta nova ganha 7 dias, contados no dia de Brasília.
alter table public.perfis alter column teste_ate set default ((now() at time zone 'America/Sao_Paulo')::date + 7);

-- 2) Quem paga durante o teste não perde os dias que faltavam: os dias pagos começam depois do fim do teste.
create or replace function public.aplicar_pagamentos(alvo_email text) returns void
language plpgsql security definer set search_path = public as
$$ declare p record; uid uuid; begin
  select id into uid from perfis where lower(email) = lower(alvo_email) limit 1;
  if uid is null then return; end if;
  for p in select * from pagamentos
           where lower(email) = lower(alvo_email) and status = 'approved' and not aplicado
           order by aprovado_em nulls last
           for update loop
    update perfis set pago_ate = greatest(coalesce(pago_ate, current_date), coalesce(teste_ate, current_date), current_date) + p.dias
      where id = uid;
    update pagamentos set aplicado = true where id = p.id;
  end loop;
end $$;
revoke all on function public.aplicar_pagamentos(text) from public, anon, authenticated;
grant execute on function public.aplicar_pagamentos(text) to service_role;

-- 3) Números do admin: separa quem está no teste e mede quantos viram pagantes.
create or replace function public.resumo_clientes() returns json
language plpgsql stable security definer set search_path = public as
$$ declare hoje date := (now() at time zone 'America/Sao_Paulo')::date; r json;
begin
  if not eh_admin() then raise exception 'Somente o administrador'; end if;
  with c as (
    select p.*, greatest(p.teste_ate, p.pago_ate) as acesso_ate,
      exists (select 1 from pagamentos g where lower(g.email) = lower(p.email) and g.status = 'approved' and g.valor > 0) as pagou
    from perfis p
    where not p.admin
      and lower(coalesce(p.email,'')) not in ('nao-responda@trilhanova.shop','pelecoreana@verdadeoculta.shop')
      and p.email not like '%.comll'
  )
  select json_build_object(
    'total',        count(*),
    'com_acesso',   count(*) filter (where acesso_ate >= hoje),
    'pagantes',     count(*) filter (where pago_ate >= hoje and pagou),
    'cortesia',     count(*) filter (where pago_ate >= hoje and not pagou),
    'em_teste',     count(*) filter (where teste_ate >= hoje and (pago_ate is null or pago_ate < hoje)),
    'vencidos',     count(*) filter (where acesso_ate is null or acesso_ate < hoje),
    'vencem_7d',    count(*) filter (where acesso_ate between hoje and hoje + 7),
    'ativos_24h',   count(*) filter (where visto_em > now() - interval '24 hours'),
    'ativos_7d',    count(*) filter (where visto_em > now() - interval '7 days'),
    'novos_7d',     count(*) filter (where criado_em > now() - interval '7 days'),
    'teste_inicios',  count(*) filter (where criado_em >= '2026-12-03 03:00:00+00'),
    'teste_pagaram',  count(*) filter (where criado_em >= '2026-12-03 03:00:00+00' and pagou),
    'teste_acabaram', count(*) filter (where criado_em >= '2026-12-03 03:00:00+00' and teste_ate < hoje)
  ) into r from c;
  return r;
end $$;
revoke all on function public.resumo_clientes() from public, anon;
grant execute on function public.resumo_clientes() to authenticated;
