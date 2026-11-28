-- Etapas novas do funil da página de vendas: viu o preço ('preco'), chegou na metade ('meio'), tocou em "Quero o meu" ('topo')
alter table public.eventos drop constraint if exists eventos_tipo_check;
alter table public.eventos add constraint eventos_tipo_check check (tipo in ('visita','assinar','pix','cartao','preco','meio','topo'));

create or replace function public.registrar_evento(p_tipo text, p_origem text, p_visitante text) returns void
language plpgsql security definer set search_path = public as
$$ declare v text := left(coalesce(p_visitante,''), 40);
begin
  if p_tipo not in ('visita','assinar','pix','cartao','preco','meio','topo') or v = '' then return; end if;
  if exists (select 1 from eventos where visitante = v and tipo = p_tipo and criado_em > now() - interval '12 hours') then return; end if;
  insert into eventos (tipo, origem, visitante)
  values (p_tipo, left(lower(coalesce(nullif(trim(p_origem),''),'direto')), 20), v);
end $$;
revoke all on function public.registrar_evento(text,text,text) from public;
grant execute on function public.registrar_evento(text,text,text) to anon, authenticated;
