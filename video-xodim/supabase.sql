-- Video xodim holati. Supabase → SQL Editor'da bir marta ishga tushiring.
create table if not exists public.video_posts (
  id bigserial primary key,
  seriya text not null,
  epizod int not null default 0,
  nomi text,
  sana date,
  slot text,
  holat text not null,          -- tayyorlanmoqda | tasdiq_kutilmoqda | tasdiqlandi | joylandi | bekor | xato | muddati_otdi
  caption text,
  video_url text,
  media_id text,
  xato text,
  created_at timestamptz default now(),
  updated_at timestamptz default now()
);
alter table public.video_posts enable row level security;  -- faqat service key bilan ishlaydi

-- Instagram videoni ochiq havoladan yuklab oladi: ochiq "reels" bucket
insert into storage.buckets (id, name, public) values ('reels', 'reels', true) on conflict (id) do nothing;
