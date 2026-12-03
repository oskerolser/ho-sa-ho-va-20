-- Run once in the Supabase SQL Editor. No public API access to these tables.
create schema if not exists ho20;
revoke all on schema ho20 from public, anon, authenticated;
create table if not exists ho20.players (
 id text primary key, name text not null check (char_length(name) between 1 and 32), name_key text not null unique
);
create table if not exists ho20.sessions (
 id text primary key, player_id text not null references ho20.players(id),
 target text not null check(target in ('1','2','3','4','5','6','7','8','9','10','11','12','13','14','15','16','17','18','19','20','Bull')),
 mode text not null check(mode in ('free','test')),
 throws text not null check(throws ~ '^[01]{1,2000}$'),
 at text not null, group_id text not null,
 check(mode <> 'test' or char_length(throws)=100)
);
create index if not exists sessions_player_target on ho20.sessions(player_id,target,at);
create table if not exists ho20.goals (
 id text primary key, player_id text not null references ho20.players(id), target text not null,
 kind text not null check(kind in ('streak','percent','darts','tests','rating')), amount integer not null check(amount>0),
 period text not null check(period in ('all','week','month')), created text not null, archived integer not null default 0 check(archived in (0,1))
);
alter table ho20.players enable row level security;
alter table ho20.sessions enable row level security;
alter table ho20.goals enable row level security;
revoke all on all tables in schema ho20 from public, anon, authenticated;
