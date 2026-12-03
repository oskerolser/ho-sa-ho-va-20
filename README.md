# Ho sa ho va 20 · Streamlit Edition 6.1 (beta)
**Seriøs statistikk. Useriøse folk.** En felles, tillitsbasert dartapp. Ingen spillerinnlogging.

## 1. GitHub
Opprett et repository, f.eks. `ho-sa-ho-va-20`, på github.com. Privat er fint; gi Streamlit tilgang når du kobler til. Pakk ut ZIP lokalt og last opp filene **inni** mappen slik at `app.py`, `requirements.txt`, `rating.py`, `training.py`, `storage.py` og `schema.sql` ligger i roten. Ta med `.streamlit/config.toml` og `.gitignore` (skjulte filer). Ikke last opp ekte secrets eller databasefiler. Hvis du bruker nettleserens opplasting og skjulte filer ikke følger med, opprett dem via Add file > Create new file. Ingen passord må ligge i repoet.

## 2. Supabase (permanent lagring)
1. Opprett gratis prosjekt på https://supabase.com/dashboard, f.eks. `ho-sa-ho-va-20`. Velg nærmeste tilgjengelige EU-region; lag et sterkt databasepassord, og lagre det privat.
2. Åpne SQL Editor > New query. Kopier **hele** `schema.sql` fra pakken, lim inn og trykk Run. Dette oppretter tre tabeller i et eget skjema `ho20` med RLS og ingen tilgang for anonyme API-brukere. Ikke eksponer skjemaet i Data API. Appen bruker direkte PostgreSQL på serveren, ikke en offentlig API-nøkkel.
3. Klikk Connect i prosjektet og velg **Session pooler**, port 5432 (IPv4). Kopier URI-en. Bytt `[YOUR-PASSWORD]` med databasepassordet; spesialtegn i passord må URL-kodes (f.eks. `@` blir `%40`). Ikke bruk service-role/API-nøkler i stedet for databasepassord. Ikke del URI-en.
4. Veiledning: https://supabase.com/docs/guides/database/connecting-to-postgres

## 3. Streamlit Community Cloud
1. Logg inn på https://share.streamlit.io med GitHub, velg Create app / Deploy an app, og velg repoet, branch `main`, main file `app.py`. Velg Python 3.12 dersom det tilbys.
2. Sett ønsket subdomene til `hosahova20` hvis ledig.
3. Under Advanced settings > Secrets lim inn følgende med din faktiske URI (ikke send den i chat eller commit):

```toml
DATABASE_URL = "postgresql://postgres.PROJECT_REF:YOUR_PASSWORD@POOLER_HOST:5432/postgres"
```

4. Trykk Deploy. Under appens delingsinnstillinger, sørg for at appen er offentlig tilgjengelig uten Streamlit-innlogging. Kildekoden kan fortsatt være privat. Se https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy og https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management.
5. Åpne den tildelte URL-en, legg til to testspillere med kallenavn, og kjør akseptansetesten nedenfor før du deler med venner. Hvis appen viser databasefeil, sjekk URI, passord, pooler, at SQL er kjørt og at prosjektet er aktivt. Ikke legg ut skjermbilder med URI eller passord.

## 4. Praktisk akseptansetest
- Opprett to testspillere, velg begge i fri trening, registrer tre kast for A (treff, bom, treff). Auto-bytte gir B. Registrer to kast på B og angre det siste. Bekreft at A har 2/3 og B 1/1. Lagre og kontroller begge profiler.
- Åpne appen i privat nettleservindu eller på en annen mobil. Kontroller samme historikk.
- Registrer tre fulle 100-kasttester på samme felt for en testspiller. Kontroller rating = 10 ganger gjennomsnittlig treffantall, og at fri trening ikke endrer rating. Ved felles ratingtest må alle fullføre 100 kast før lagring.
- Kontroller kalender, mål, CSV/JSON og resultatlister. Bruk egne testnavn; treningsøkter kan ikke slettes via den offentlige appen. Administrator kan fjerne testdata med SQL etter sikkerhetskopi.

## Bruk og sikkerhet
- Alle som åpner nettadressen kan opprette spillere, velge andres navn, lese historikk, lagre kast og endre mål. Ingen identitetskontroll eller antispam; dette er et bevisst tillitsvalg, ikke en sikker privat klubb. Bruk kallenavn, del lenken med gjengen. Hvis fremmede begynner å tukle, kan vi innføre en felles klubbkode uten personlige passord.
- Ingen sletting av treningsøkter i appen. Mål kan arkiveres etter bekreftelse. Ta jevnlig sikkerhetskopi: eksporter spillerens JSON/CSV, og ta en full databasebackup separat (f.eks. `pg_dump --schema=ho20` med sikker lokal tilkobling). Gratis Supabase garanterer ikke automatiske sikkerhetskopier. Bruk dedikert prosjekt, hold databasepassordet i Streamlit Secrets; for større offentlig bruk bør en egen begrenset databasebruker, tilgangskontroll og sikkerhetsgjennomgang legges til.
- Kast under en økt ligger i Streamlits nettleserøkt inntil du trykker Lagre hele økten. Oppdatering/lukking av siden eller omstart kan miste ulagrede kast. Etter et lagringsforsøk låses kastloggen og samme UUID-er brukes ved nytt forsøk. Felleslagring skjer i én transaksjon: alt eller ingenting. Det er ikke sanntidsdeling av en aktiv treningsøkt mellom enheter; én enhet registrerer en fellesøkt, andre ser lagrede data ved neste interaksjon/oppdatering.
- Treff/bom per pil, maks 2000 piler i fri økt. Auto-bytte etter tre piler, manuelt bytte mulig, angre siste registrerte pil på tvers av spillere. Ingen treffrekke over separate lagrede økter. Ved felles fri økt uten kast på en spiller, får vedkommende ingen tom økt. Felles ratingtest krever 100 piler fra alle valgte spillere.
- Alle S/D/T i valgt tall teller 1; begge bullringer teller 1. Separate ratinger per målfelt. Første tre komplette tester gir startnivå. Deretter siste opptil fem tester. Wilson 95 %-intervall (veiledende ved korrelerte kast). Handicap Z fra beta-binomial prediktiv modell mot 3–5 tidligere tester. All-time beste handicap og 100-test på resultatlista. Beat Yourself viser fremgang/beste test og siste Z. Ingen tidsavhengig straff.
- Kalender viser aktivitetsdager og kast, uten daglige streaks. Mål: valgfritt all-time/uke/måned; prosent krever minst 100 kast. Mål kan arkiveres og erstattes. Rangnavn og terskler i rating.py. Ingen gammel historikkimport ennå, ingen offline/PWA, ingen separate klubbgrupper. Dette er en ny delt beta, ikke en bit-for-bit kopi av v5.
- Gratis hosting kan gå i hvilemodus (Streamlit etter 12 timer), og Supabase Free kan pauses ved lav aktivitet over en uke. Da må appen/prosjektet vekkes; lagrede data skal ikke nullstilles ved vanlig omstart. Gratisgrensene kan endres.

## Lokal test (valgfritt)
Installer Python 3.12 og kjør i prosjektmappen:

```
python -m pip install -r requirements.txt
python -m unittest -v test_core test_voice
```

For lokal SQLite-demo (ikke for produksjon):
macOS/Linux: `HO20_LOCAL_DB=demo.sqlite3 streamlit run app.py`
PowerShell: `$env:HO20_LOCAL_DB="demo.sqlite3"; streamlit run app.py`

Teststatus: 16 automatiske tester med SQLite, Python-kompilering og JavaScript-syntakskontroll utført. Streamlit- og psycopg-pakkene var ikke tilgjengelige i byggmiljøet, så faktisk nettleser/mikrofon, Streamlit-integrasjon, Supabase/PostgreSQL og cloud-publisering er ikke verifisert. Gjennomfør akseptansetesten før bruk.

## Stemmestyring (6.1 beta)
- Under aktiv trening: huk av Stemmestyring, trykk Lytt til kast, tillat mikrofon, og si «treff», «bom», «treff bom treff» eller «angre». Opptil tre kast, i riktig rekkefølge. Én mikrofonaktivering per kommando, ikke kontinuerlig lytting.
- Kommandoer med ukjente ord, for mange kast, eller som kommer etter spillerbytte/angring/andre registreringer, avvises. Ingen delregistrering av en for lang kommando. Stemme-angre gjelder kun aktiv spiller; bruk den vanlige Angre-knappen for å angre over et spillerbytte. Sjekk visningen etter hver kommando.
- Bruk helst en nettleser med Web Speech API, f.eks. Chrome. Støtte for norsk tale og mikrofon varierer med nettleser/enhet. Tale kan behandles hos nettleserens taleleverandør; appen lagrer ikke lyd. Ingen egen API-nøkkel. Vanlige knapper fungerer uavhengig av stemmen.
- Akseptansetest: Si «treff bom treff» for A, bekreft 2/3 og automatisk skifte til B. Si «bom» for B, bekreft 0/1. Si «angre», bekreft 0/0. Test med to piler igjen at en trepilskommando avvises. Test på egen mobil før bruk i gjengen.
