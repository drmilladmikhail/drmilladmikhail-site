-- خريطة العلاقة (Partner Sync): couples test storage and logic.
-- Tables live in the private schema with RLS on and no grants: only the SECURITY DEFINER
-- functions below can touch them. Each person holds a secret link token; only its sha256 is stored.
-- Answers are never returned to anyone: the result is computed here and only the summary leaves.

create table if not exists private.rm_couples (
  id uuid primary key default gen_random_uuid(),
  code text unique not null,
  created_at timestamptz not null default now(),
  expires_at timestamptz not null default now() + interval '90 days',
  result jsonb,
  result_at timestamptz,
  booked int not null default 0
);

create table if not exists private.rm_members (
  id uuid primary key default gen_random_uuid(),
  couple_id uuid not null references private.rm_couples(id) on delete cascade,
  slot smallint not null check (slot in (1, 2)),
  token_hash text unique not null,
  display_name text,
  answers jsonb,
  safety boolean not null default false,
  completed_at timestamptz,
  created_at timestamptz not null default now(),
  unique (couple_id, slot)
);

alter table private.rm_couples enable row level security;
alter table private.rm_members enable row level security;
revoke all on private.rm_couples, private.rm_members from anon, authenticated, public;

create or replace function private.rm_hash(p_token text) returns text
language sql immutable set search_path = '' as
$$ select encode(extensions.digest(coalesce(p_token, ''), 'sha256'), 'hex') $$;

create or replace function private.rm_clean_name(p text) returns text
language sql immutable set search_path = '' as
$$ select nullif(left(regexp_replace(trim(coalesce(p, '')), '[<>{}\\]', '', 'g'), 30), '') $$;

create or replace function private.rm_me(p_token text) returns private.rm_members
language sql stable security definer set search_path = '' as
$$ select m.* from private.rm_members m join private.rm_couples c on c.id = m.couple_id
   where m.token_hash = private.rm_hash(p_token) and c.expires_at > now() $$;

-- Create a relationship: returns the invite code and the creator's secret token.
create or replace function private.rmap_create(p_name text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  v_code text; v_token text; v_id uuid; i int;
  alphabet constant text := 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
begin
  delete from private.rm_couples where expires_at < now();
  loop
    v_code := '';
    for i in 1..8 loop
      v_code := v_code || substr(alphabet, 1 + (get_byte(extensions.gen_random_bytes(1), 0) % length(alphabet)), 1);
    end loop;
    exit when not exists (select 1 from private.rm_couples where code = v_code);
  end loop;
  v_token := encode(extensions.gen_random_bytes(24), 'hex');
  insert into private.rm_couples (code) values (v_code) returning id into v_id;
  insert into private.rm_members (couple_id, slot, token_hash, display_name)
    values (v_id, 1, private.rm_hash(v_token), private.rm_clean_name(p_name));
  return jsonb_build_object('code', v_code, 'token', v_token);
end $$;

-- Join with a code: returns the partner's secret token.
create or replace function private.rmap_join(p_code text, p_name text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_c private.rm_couples; v_token text;
begin
  select * into v_c from private.rm_couples
   where code = upper(regexp_replace(coalesce(p_code, ''), '[^A-Za-z0-9]', '', 'g')) and expires_at > now();
  if v_c.id is null then return jsonb_build_object('error', 'not_found'); end if;
  if exists (select 1 from private.rm_members where couple_id = v_c.id and slot = 2) then
    return jsonb_build_object('error', 'full');
  end if;
  v_token := encode(extensions.gen_random_bytes(24), 'hex');
  insert into private.rm_members (couple_id, slot, token_hash, display_name)
    values (v_c.id, 2, private.rm_hash(v_token), private.rm_clean_name(p_name));
  return jsonb_build_object('token', v_token);
end $$;

-- Where things stand. A partner who flagged a safety question always looks "not finished yet".
create or replace function private.rmap_status(p_token text) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare v_me private.rm_members; v_p private.rm_members; v_code text;
begin
  v_me := private.rm_me(p_token);
  if v_me.id is null then return jsonb_build_object('error', 'not_found'); end if;
  select * into v_p from private.rm_members where couple_id = v_me.couple_id and slot <> v_me.slot;
  select code into v_code from private.rm_couples where id = v_me.couple_id;
  return jsonb_build_object(
    'code', v_code, 'slot', v_me.slot, 'name', v_me.display_name,
    'done', v_me.completed_at is not null, 'safety', v_me.safety,
    'partner_joined', v_p.id is not null, 'partner_name', v_p.display_name,
    'partner_done', v_p.completed_at is not null and not v_p.safety,
    'ready', v_me.completed_at is not null and not v_me.safety and v_p.completed_at is not null and not v_p.safety);
end $$;

create or replace function private.rm_compute(p_couple uuid) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare
  a private.rm_members; b private.rm_members;
  r record; ax text; k text; w int; agree bool; und bool;
  items jsonb := '{}'::jsonb; axes jsonb := '{}'::jsonb; cnt jsonb; mines jsonb; sev int;
begin
  select * into a from private.rm_members where couple_id = p_couple and slot = 1;
  select * into b from private.rm_members where couple_id = p_couple and slot = 2;
  for r in select key, value from jsonb_each(a.answers) where key ~ '^[a-z]+[0-9]+$' and b.answers ? key loop
    ax := regexp_replace(r.key, '[0-9]+$', '');
    agree := (r.value->>'me') = (b.answers->r.key->>'me');
    und := (r.value->>'guess') = (b.answers->r.key->>'me') and (b.answers->r.key->>'guess') = (r.value->>'me');
    w := coalesce((r.value->>'w')::int, 2) + coalesce((b.answers->r.key->>'w')::int, 2);
    k := case when agree and und then 'solid' when agree then 'treasure'
              when und then 'safe' when w >= 4 then 'mine' else 'safe' end;
    items := jsonb_set(items, array[ax], coalesce(items->ax, '[]'::jsonb) ||
             jsonb_build_array(jsonb_build_object('id', r.key, 'k', k, 'w', w)));
  end loop;
  for ax in select jsonb_object_keys(items) loop
    select jsonb_object_agg(kk, n) into cnt from (
      select e->>'k' kk, count(*) n from jsonb_array_elements(items->ax) e group by 1) s;
    select coalesce(jsonb_agg(e->>'id' order by (e->>'w')::int desc), '[]'::jsonb), coalesce(sum((e->>'w')::int), 0)
      into mines, sev from jsonb_array_elements(items->ax) e where e->>'k' = 'mine';
    axes := axes || jsonb_build_object(ax, jsonb_build_object(
      'k', case when jsonb_array_length(mines) > 0 then 'mine'
                when coalesce((cnt->>'safe')::int, 0) >= 2 then 'safe'
                when coalesce((cnt->>'treasure')::int, 0) >= 1 then 'treasure'
                else 'solid' end,
      'mines', mines, 'sev', sev,
      'safe', (select coalesce(jsonb_agg(e->>'id'), '[]'::jsonb) from jsonb_array_elements(items->ax) e where e->>'k' = 'safe'),
      'treasure', (select coalesce(jsonb_agg(e->>'id'), '[]'::jsonb) from jsonb_array_elements(items->ax) e where e->>'k' = 'treasure')));
  end loop;
  return jsonb_build_object('axes', axes,
    'repair', jsonb_build_object(
      '1', (select coalesce(jsonb_object_agg(key, value->'me'), '{}'::jsonb) from jsonb_each(a.answers) where key like 'repair%'),
      '2', (select coalesce(jsonb_object_agg(key, value->'me'), '{}'::jsonb) from jsonb_each(b.answers) where key like 'repair%')));
end $$;

-- Save one person's answers. Shape: {"money1": {"me":0-2, "guess":0-2, "w":1-3}, ...}
create or replace function private.rmap_submit(p_token text, p_answers jsonb, p_safety boolean) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_me private.rm_members; v_clean jsonb := '{}'::jsonb; r record; v_other private.rm_members;
begin
  v_me := private.rm_me(p_token);
  if v_me.id is null then return jsonb_build_object('error', 'not_found'); end if;
  if jsonb_typeof(p_answers) <> 'object' then return jsonb_build_object('error', 'bad_answers'); end if;
  for r in select key, value from jsonb_each(p_answers) limit 60 loop
    if r.key ~ '^[a-z]{2,12}[0-9]{1,2}$' and jsonb_typeof(r.value) = 'object'
       and (r.value->>'me') in ('0','1','2') and (r.value->>'guess') in ('0','1','2') and (r.value->>'w') in ('1','2','3') then
      v_clean := v_clean || jsonb_build_object(r.key, jsonb_build_object(
        'me', (r.value->>'me')::int, 'guess', (r.value->>'guess')::int, 'w', (r.value->>'w')::int));
    end if;
  end loop;
  update private.rm_members set answers = v_clean, safety = coalesce(p_safety, false), completed_at = now()
   where id = v_me.id;
  select * into v_other from private.rm_members where couple_id = v_me.couple_id and slot <> v_me.slot;
  if v_other.completed_at is not null then
    update private.rm_couples set result = private.rm_compute(v_me.couple_id), result_at = now()
     where id = v_me.couple_id;
  end if;
  return jsonb_build_object('ok', true);
end $$;

-- The shared report: only when both finished and nobody flagged a safety question.
create or replace function private.rmap_result(p_token text) returns jsonb
language plpgsql stable security definer set search_path = '' as $$
declare v_me private.rm_members; v_p private.rm_members; v_c private.rm_couples;
begin
  v_me := private.rm_me(p_token);
  if v_me.id is null then return jsonb_build_object('error', 'not_found'); end if;
  select * into v_p from private.rm_members where couple_id = v_me.couple_id and slot <> v_me.slot;
  select * into v_c from private.rm_couples where id = v_me.couple_id;
  if v_me.completed_at is null or v_me.safety or v_p.completed_at is null or v_p.safety or v_c.result is null then
    return jsonb_build_object('ready', false);
  end if;
  return v_c.result || jsonb_build_object('ready', true, 'slot', v_me.slot,
    'names', jsonb_build_object('1', case when v_me.slot = 1 then v_me.display_name else v_p.display_name end,
                                '2', case when v_me.slot = 2 then v_me.display_name else v_p.display_name end),
    'at', v_c.result_at);
end $$;

create or replace function private.rmap_delete(p_token text) returns jsonb
language plpgsql security definer set search_path = '' as $$
declare v_me private.rm_members;
begin
  v_me := private.rm_me(p_token);
  if v_me.id is null then return jsonb_build_object('error', 'not_found'); end if;
  delete from private.rm_couples where id = v_me.couple_id;
  return jsonb_build_object('ok', true);
end $$;

create or replace function private.rmap_booked(p_token text) returns void
language plpgsql security definer set search_path = '' as $$
declare v_me private.rm_members;
begin
  v_me := private.rm_me(p_token);
  if v_me.id is not null then update private.rm_couples set booked = booked + 1 where id = v_me.couple_id; end if;
end $$;

-- Admin: counts only. No names, no answers, no safety flags.
create or replace function private.rmap_admin_overview() returns jsonb
language plpgsql stable security definer set search_path = '' as $$
begin
  if not private.is_admin() then raise exception 'not allowed'; end if;
  return jsonb_build_object(
    'total', (select count(*) from private.rm_couples where expires_at > now()),
    'ready', (select count(*) from private.rm_couples where result is not null and expires_at > now()),
    'booked', (select coalesce(sum(booked), 0) from private.rm_couples),
    'mines', (select coalesce(jsonb_agg(jsonb_build_object('axis', ax, 'n', n) order by n desc), '[]'::jsonb) from (
               select key ax, count(*) n from private.rm_couples c, jsonb_each(c.result->'axes')
                where value->>'k' = 'mine' and c.expires_at > now() group by key) s),
    'recent', (select coalesce(jsonb_agg(row_to_json(t) order by t.created_at desc), '[]'::jsonb) from (
               select c.id, left(c.code, 4) || '-••••' as code, c.created_at, c.expires_at,
                      (select count(*) from private.rm_members m where m.couple_id = c.id) as members,
                      (select count(*) from private.rm_members m where m.couple_id = c.id and m.completed_at is not null and not m.safety) as finished,
                      c.result is not null as ready
                 from private.rm_couples c where c.expires_at > now() order by c.created_at desc limit 50) t));
end $$;

create or replace function private.rmap_admin_delete(p_id uuid) returns void
language plpgsql security definer set search_path = '' as $$
begin
  if not private.is_admin() then raise exception 'not allowed'; end if;
  delete from private.rm_couples where id = p_id;
end $$;

-- Public wrappers (the API surface), same pattern as the therapist pages.
create or replace function public.rmap_create(p_name text) returns jsonb language sql set search_path = '' as $$ select private.rmap_create(p_name) $$;
create or replace function public.rmap_join(p_code text, p_name text) returns jsonb language sql set search_path = '' as $$ select private.rmap_join(p_code, p_name) $$;
create or replace function public.rmap_status(p_token text) returns jsonb language sql stable set search_path = '' as $$ select private.rmap_status(p_token) $$;
create or replace function public.rmap_submit(p_token text, p_answers jsonb, p_safety boolean) returns jsonb language sql set search_path = '' as $$ select private.rmap_submit(p_token, p_answers, p_safety) $$;
create or replace function public.rmap_result(p_token text) returns jsonb language sql stable set search_path = '' as $$ select private.rmap_result(p_token) $$;
create or replace function public.rmap_delete(p_token text) returns jsonb language sql set search_path = '' as $$ select private.rmap_delete(p_token) $$;
create or replace function public.rmap_booked(p_token text) returns void language sql set search_path = '' as $$ select private.rmap_booked(p_token) $$;
create or replace function public.rmap_admin_overview() returns jsonb language sql stable set search_path = '' as $$ select private.rmap_admin_overview() $$;
create or replace function public.rmap_admin_delete(p_id uuid) returns void language sql set search_path = '' as $$ select private.rmap_admin_delete(p_id) $$;

-- Internal helpers are not part of the API.
revoke execute on function private.rm_compute(uuid), private.rm_me(text) from anon, authenticated, public;
