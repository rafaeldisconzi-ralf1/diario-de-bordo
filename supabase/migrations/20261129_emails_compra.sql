-- E-mails automáticos de compra (função 'emails'): pagamento confirmado e Pix que venceu
alter table public.pagamentos add column if not exists email_confirmacao boolean not null default false;
alter table public.pagamentos add column if not exists email_venceu boolean not null default false;
-- o que veio antes desta data não recebe e-mail retroativo
update public.pagamentos set email_confirmacao = true, email_venceu = true where criado_em < '2026-11-29 12:50+00';

create or replace function public.chamar_emails() returns void
language plpgsql security definer set search_path = public as
$$ declare k text; begin
  select valor into k from config_privada where config_privada.chave = 'cron_key';
  if k is null then return; end if;
  perform net.http_post(
    url := 'https://kmaldmypdvapihsxpfmz.supabase.co/functions/v1/emails',
    headers := jsonb_build_object('Content-Type','application/json','x-cron', k),
    body := '{}'::jsonb);
end $$;
revoke all on function public.chamar_emails() from public, anon, authenticated;
select cron.unschedule('emails-compra') where exists (select 1 from cron.job where jobname = 'emails-compra');
select cron.schedule('emails-compra', '*/5 * * * *', 'select public.chamar_emails()');
