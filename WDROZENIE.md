# plan-mode — wdrożenie

Wersja wtyczki przy ostatniej aktualizacji: 1.0.0-pl.1 (`plugin.yaml:2`)

Ten plik opisuje, jak postawić wtyczkę **plan-mode** (tryb planowania) na własnym Hermesie (Zosia) albo odtworzyć ją po awarii (Paulina). Pełny opis działania jest w angielskim [`README.md`](README.md); tu go nie kopiuję, tylko linkuję do sekcji i dopisuję to, czego README nie ma. Ścieżki oznaczone „(prywatne Pauliny) — do zastąpienia własnym” są tylko z jej instalacji.

## Do czego służy

Wtyczka zamienia komendę `/plan` w wymuszony tryb planowania: agent tylko czyta i pisze plan, a zapisy i komendy zmieniające pliki czekają, aż go zatwierdzisz jedną kartą (zatwierdź i przyjmuj zmiany plików, zatwierdź i sprawdzaj każdą zmianę pliku, albo „planuj dalej”). Po zatwierdzeniu agent wykonuje plan w tej samej turze. Szczegóły: README → [Quick start](README.md#quick-start), [How it works](README.md#how-it-works).

Źródło: `README.md:1-27`, `plugin.yaml:3`.

## Skąd bierze dane i gdzie je trzyma

| Dane | Źródło (plik / baza / repo / Drive / API) | Ścieżka domyślna | Zmienna env nadpisująca | Zapis czy odczyt |
|---|---|---|---|---|
| Pliki planów | pliki Markdown w katalogu roboczym sesji | `<cwd>/.hermes/plans/RRRR-MM-DD_GGMMSS-<slug>.md` | brak | zapis: agent (jedyny zapis dozwolony w trybie planowania); odczyt: `/planmode show` |
| Stan trybu (faza, rewizja, lista śledzonych plików) | magazyn stanu wtyczki Hermesa (`ctx.state`), bez własnej bazy | zarządza go Hermes | brak | zapis i odczyt przez wtyczkę |
| Ustawienia wtyczki | `config.yaml` Hermesa | `$HERMES_HOME/config.yaml` (u Pauliny `/opt/data/config.yaml`) | `HERMES_HOME` (katalog domowy Hermesa) | odczyt |
| Skill formatu planu (opcjonalny) | katalog skilla | `$HERMES_HOME/skills/<kategoria>/plan-zadania/SKILL.md` (u Pauliny `/opt/data/skills/autonomous-ai-agents/plan-zadania/`) | brak | odczyt przez `skill_view` |

Wtyczka nie ma własnej bazy ani plików danych poza planami.

Źródło: `README.md:127-129` (sekcja Commands, wzór nazwy pliku planu), `plan_mode/plugin.py:610-650` (`ctx.state`), `plan_mode/plugin.py:1607-1613` (`_config`), `ls /opt/data/skills/autonomous-ai-agents/plan-zadania/` (jeden plik: `SKILL.md`).

## Zasady plików: tworzenie, nazwy, przechowywanie

1. Plan pisze agent, nie Ty. Katalog `<cwd>/.hermes/plans` powstaje przy pierwszym `/planmode on`; zatwierdzony tekst edytowanego planu trafia jako nowy plik do `.hermes/plans/approved/` (README → [Disclosure](README.md#disclosure), `README.md:762-763`).
2. Wzór nazwy: `RRRR-MM-DD_GGMMSS-<slug>.md`. Zapisy muszą używać ścieżki bezwzględnej pod tym katalogiem; ścieżki względne są odrzucane (README → [Commands](README.md#commands)).
3. Plany leżą w projekcie (katalog roboczy sesji), nie w katalogu Hermesa. Nikt ich nie czyści automatycznie; kasujesz je ręcznie (NIEPOTWIERDZONE: w kodzie nie znalazłem czyszczenia katalogu planów).
4. Nie edytuj ręcznie pliku planu w trakcie oczekiwania na zatwierdzenie, chyba że przez `/planmode edit` i `/planmode show` (README → [Editing a plan before approving](README.md#editing-a-plan-before-approving)). Zatwierdzenie zmienionego pliku wymaga pełnego `show` tej wersji.
5. Dodaj `.hermes/plans/` do `.gitignore` projektu, jeśli nie chcesz planów w repo (zalecenie, nie wymóg wtyczki).

Źródło: `README.md:131-186`.

## Wtyczki i toolsety (plugins / toolsets)

- **Wtyczka:** `plan-mode`, rodzaj `standalone`, wymaga Hermesa `>=0.21.3` (`plugin.yaml:1,6,7`). Nie wymaga żadnej innej wtyczki.
- **Narzędzie (tool):** `plan_mode` (`plugin.yaml:8-9`, rejestracja `plan_mode/plugin.py:570`). Agent zgłasza nim plan akcją `submit`; akcja `status` pokazuje stan.
- **Toolset:** `plan-mode`. U Pauliny wpisany jawnie na listach platform `cli` i `telegram` (`/opt/data/config.yaml:1165-1166`) oraz w `known_plugin_toolsets` (`config.yaml:2139,2150`; tę listę Hermes uzupełnia sam, nie edytuj jej ręcznie).
- **Komendy:** `/plan` (komenda rdzenia Hermesa, wtyczka dodaje wymuszenie) i `/planmode` (komenda wtyczki, `plan_mode/plugin.py:564`). Tabela podkomend: README → [Commands](README.md#commands).
- **Hooki:** 11, lista w `plugin.yaml:10-21` (m.in. `pre_tool_call` blokuje narzędzia zmieniające pliki, `pre_approval_request` i `post_approval_response` obsługują kartę zatwierdzenia).
- **Skill w repo:** `plan-mode-report-problem` (`skills/plan-mode-report-problem/SKILL.md`), rejestrowany przez `ctx.register_skill` (`plan_mode/plugin.py:597-603`). To skill do zgłaszania błędów: agent zbiera diagnostykę, pisze zgłoszenie, pokazuje je Tobie i niczego nie wysyła bez Twojej zgody. Nie wymaga żadnej instalacji poza samą wtyczką. Na Hermesie 0.21.6+ agent widzi go na liście skilli; na starszym poproś o skill po pełnej nazwie `plan-mode:plan-mode-report-problem` (README → [Troubleshooting and reporting a bug](README.md#troubleshooting-and-reporting-a-bug)).

Zakres tego, co tryb blokuje, a czego nie: README → [What is allowed in plan mode](README.md#what-is-allowed-in-plan-mode), [Known limitations](README.md#known-limitations).

## Wpisy w config.yaml

Wszystkie klucze w `$HERMES_HOME/config.yaml`. Tu są same klucze, bez wartości sekretów (wtyczka nie ma żadnych sekretów).

1. `plugins.enabled` — lista musi zawierać `plan-mode`. U Pauliny linia 68 (`config.yaml:57-68`).
2. `plugins.entries.plan-mode.settings.plan_skill` — nazwa skilla z formatem planu. U Pauliny: `plan-zadania` (`config.yaml:78-80`, klucz `plan_skill` w linii 80). Puste lub brak klucza = wtyczka używa wbudowanego stylu planu (`plan_style`, domyślnie `compact`). Nazwa musi być samą nazwą skilla; ścieżki, zdania i bardzo długie wartości są ignorowane (`plan_mode/plugin.py:1927-1931`).
3. U Pauliny obok `plan_skill` stoją `agent_hint: false` i `allow_commits: false` (`config.yaml:81-82`). To jej wybory, nie wymóg. `allow_commits: false` jest też domyślne; `agent_hint` domyślnie `true`.
4. `platform_toolsets.<platforma>` — lista platform, na których model ma widzieć narzędzie, ma zawierać `plan-mode` (u Pauliny `cli` i `telegram`, `config.yaml:1165-1166`).

Pozostałe ustawienia (`enforce_builtin_plan`, `footer`, `plan_style`, `plan_profile`, `approval_card`, `extra_allowed_tools`) mają sensowne domyślne wartości (`plugin.yaml:23-72`); opis każdego: README → [Configuration](README.md#configuration). Ustawienia możesz też zmienić w Desktopie: Ustawienia (Settings) → Wtyczki (Plugins) → Plan mode.

Zamiast edytować plik, możesz użyć komendy (wtyczka = plugin):

```bash
hermes plugins enable plan-mode
```

`plan_skill` ustaw w formularzu Desktopu albo wpisem w `config.yaml` pod `plugins.entries.plan-mode.settings`.

Uwaga: gdy w `config.yaml` włączone jest `skills.inline_shell`, wtyczka blokuje `skill_view` w trybie planowania i wraca do stylu planu, ignorując `plan_skill` (`plan_mode/plugin.py:233-241,1933-1936`; README:242). U Pauliny klucza `inline_shell` w `config.yaml` nie ma (`grep -n inline_shell /opt/data/config.yaml` pusto), więc `plan_skill` działa.

## Zależności systemowe

- Żadnych dodatkowych bibliotek do działania: `plugin.yaml` nie deklaruje zależności pip. Wtyczka działa w procesie Hermesa (`plugins.isolation: host`, wynik `hermes plugins validate .`).
- Hermes `>=0.21.3` dla klasycznego CLI; `>=0.21.5` dla Desktopu, TUI i bramki komunikatorów; zalecane `0.21.6` (README → [Compatibility](README.md#compatibility)). Serwer Pauliny: Hermes `v0.22.7` (`hermes --version`).
- Do testów repo (nie do działania): `pytest` i `pyyaml` (`.github/workflows/ci.yml`, krok `pip install pytest pyyaml`).
- Dostęp do repo: u Pauliny `origin` to `git@github.com:Paullina26/hermes-plan-mode.git` (fork, `git remote -v`), `upstream` to `https://github.com/100yenadmin/hermes-plan-mode.git`. Potrzebny klucz SSH do GitHuba (prywatne Pauliny: wpis `Host` w `~/.ssh/config` — do zastąpienia własnym). Czy fork Pauliny jest prywatny: (NIEPOTWIERDZONE).
- Brak kluczy API, tokenów i OAuth.

## Crony i skrypty

| Cron (nazwa z `hermes cron list`) | Skrypt w /opt/data/scripts | Harmonogram | Co się psuje bez niego |
|---|---|---|---|
| (brak) | — | — | Nic. Wtyczka nie ma crona ani skryptu. |

Źródło: `grep -c 'plan.mode\|planmode' /opt/data/cron/jobs.json` → `0`; w repo nie ma katalogu `scripts`.

## Skille i reguły SOUL

1. **`plan-zadania`** (skill Pauliny, format planu). Wskazany w `plan_skill`, nadpisuje styl planu wtyczki: agent ładuje go `skill_view` i pisze plan w jego formacie (`plan_mode/render.py:136-138`). U Pauliny leży w `/opt/data/skills/autonomous-ai-agents/plan-zadania/SKILL.md` (75 linii, (prywatne Pauliny) — do zastąpienia własnym). **Nie ma go w repo wtyczki.** Jego treść jest Pauliny (odwołuje się do jej VAULT i jej zasad), więc nowa instalacja ma dwie drogi:
   - **a)** dostać kopię od Pauliny i wstawić: `$HERMES_HOME/skills/<kategoria>/plan-zadania/SKILL.md` (kopiuj cały katalog `plan-zadania`), albo
   - **b)** napisać własny skill z formatem planu, nazwać go dowolnie i wpisać tę nazwę w `plan_skill`, albo
   - **c)** zostawić `plan_skill` puste: wtyczka użyje wbudowanego stylu `compact` (README → [The lean profile](README.md#the-lean-profile-default-since-040), [Compact plans](README.md#compact-plans)). To najprostsza droga na start.
   
   Skill z (a) lub (b) musi mieć frontmatter (`name`, `description`) i nazwę zgodną z `plan_skill`.
2. **`plan-mode-report-problem`** — skill dostarczany w repo, patrz sekcja „Wtyczki i toolsety”.
3. **SOUL:** żadna reguła SOUL nie jest wymagana do działania. Wtyczka sama dokłada krótką podpowiedź (≤200 znaków) do promptu systemowego (`agent_hint`, `plan_mode/plugin.py:592-595`). U Pauliny jest wyłączona (`agent_hint: false`), a o planach przypomina jej SOUL i skill `plan-zadania` (treść SOUL: (prywatne Pauliny) — do zastąpienia własnym).

Źródło: `plan_mode/plugin.py:1927-1936`, `plan_mode/render.py:136-138`, `ls /opt/data/skills/autonomous-ai-agents/plan-zadania/`.

## Instalacja od zera

Zakładam działającego Hermesa w wersji co najmniej 0.21.5 (zalecane 0.21.6). Pełna instrukcja angielska: README → [Install](README.md#install).

1. **Zainstaluj wtyczkę** (plugin) z włączeniem (`--enable` = włącz od razu). Wersja Pauliny, z jej forka:
   ```bash
   hermes plugins install git@github.com:Paullina26/hermes-plan-mode.git --enable
   ```
   Wersja oryginalna (angielska, bez polskich zmian) wg README:
   ```bash
   hermes plugins install 100yenadmin/hermes-plan-mode --ref <40-znakowy hash wydania> --enable
   ```
   `--ref` wymaga pełnego 40-znakowego hasha commita, nie tagu. Opcja `--force` nadpisuje istniejącą instalację. Źródło: `hermes plugins install --help`, README:122-126.
2. **Sprawdź wpis w config.yaml** (klucz `plugins.enabled`):
   ```bash
   hermes plugins list | grep plan-mode
   grep -n 'plan-mode' "$HERMES_HOME/config.yaml"
   ```
3. **Zdecyduj o `plan_skill`** (patrz „Skille i reguły SOUL”). Najprościej: nic nie wpisuj. Chcesz format Pauliny: skopiuj skill `plan-zadania` i ustaw `plan_skill: plan-zadania` w Desktopie (Settings → Plugins → Plan mode).
4. **Dodaj toolset** `plan-mode` do platform, których używasz (toolset = zestaw narzędzi, platform = platforma). Jeśli `hermes tools list --platform cli` go nie pokazuje:
   ```bash
   hermes tools enable plan-mode --platform cli
   ```
   (NIEPOTWIERDZONE: nie wykonałem tej komendy. U Pauliny wpis jest w `config.yaml:1165-1166`, ale `hermes tools list --platform cli` uruchomione z profilu `dokumentalista` pokazało `plan-mode` jako `disabled`; to inny profil niż `default`, więc nie wiem, czy to błąd, czy reguła profilu.)
5. **Zrestartuj** uruchomione sesje CLI, TUI i aplikację Desktop, żeby wczytały wtyczkę. Bramkę komunikatorów tylko jeśli ją masz:
   ```bash
   hermes gateway restart
   ```
6. W nowej sesji wykonaj **Test „działa”** poniżej.

Kolejność względem innych paneli i wtyczek: plan-mode jest niezależna, można ją postawić w dowolnej chwili.

## Test „działa”

**Test A — walidacja wtyczki** (bez uruchamiania agenta), z katalogu repo:

```bash
hermes plugins validate .
```

Oczekiwany wynik: ostatnia linia `Validation passed.` (sprawdzone na serwerze Pauliny; ostrzeżenia o prywatnych API Hermesa nie są błędem).

**Test B — testy repo** (potrzebują `pytest` i `pyyaml`, patrz „Zależności systemowe”):

```bash
python3 -I -m pytest -q
```

Oczekiwany wynik: wszystkie testy zielone. Na serwerze Pauliny żaden dostępny interpreter nie ma `pytest`, więc ten test tam nie przebiegł (`No module named pytest`); CI na GitHubu uruchamia go z `pip install pytest pyyaml`.

**Test C — ręcznie, w pustym katalogu testowym** (README → [How to test](README.md#how-to-test), szerzej `docs/manual-test.md`):

1. W nowej sesji wpisz `/plan add a hello-world script`.
2. Poproś o `pwd` albo zapis pliku poza `.hermes/plans`. Oczekiwane: oba są zablokowane.
3. Agent pisze plan i zgłasza go; pojawia się karta zatwierdzenia (albo prompt zatwierdzenia Hermesa).
4. Odrzuć: tryb zostaje włączony, agent poprawia plan.
5. Zatwierdź: agent zaczyna wykonywać plan.
6. `/planmode status` pokazuje fazę `executing`; po skończeniu lub `/planmode done` stan to `off`.

## Typowe awarie i naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `/plan` działa jak zwykły prompt, nic nie jest blokowane | wtyczka wyłączona albo sesja startowała przed instalacją | `hermes plugins enable plan-mode`, potem nowa sesja lub restart aplikacji |
| `/planmode on` odmawia w Desktopie, TUI albo na bramce | Hermes starszy niż 0.21.5 | zaktualizuj Hermesa do 0.21.6 (README → [Compatibility](README.md#compatibility)) |
| Agent nie widzi narzędzia `plan_mode` | toolset `plan-mode` nie jest na liście platformy | `hermes tools enable plan-mode --platform <platforma>`; sprawdź `platform_toolsets` |
| Plan nie ma formatu `plan-zadania` | brak skilla o tej nazwie albo włączone `skills.inline_shell` | skopiuj skill (sekcja „Skille i reguły SOUL”) albo wyłącz `inline_shell`; w razie czego wyczyść `plan_skill` |
| `/plan` zadziałał, ale zmiany idą bez zatwierdzenia | zapis przez narzędzie poza hookiem `pre_tool_call` (np. Codex app-server, TUI `/background`) | to znane ograniczenie, README → [Known limitations](README.md#known-limitations) |
| Po wpisaniu `/planmode approve` nic się nie dzieje | na bramce komendy wtyczki działają między turami | wyślij dowolną wiadomość; README → [Commands](README.md#commands) |
| Zatwierdzenie zmienionego pliku odrzucone | brak pełnego `/planmode show` tej wersji | `/planmode show <plik>`, potem `/planmode approve <plik>` |
| Wtyczka dziwnie się zachowuje | błąd w wtyczce | poproś Hermesa: „report a problem with Plan Mode” (skill `plan-mode-report-problem`); logi: `hermes logs -n 300 \| grep -iE 'plan[-_]mode'`; sekrety i prywatne ścieżki usuń przed wysłaniem |
| Błąd bezpieczeństwa (blokada ominięta, zapis poza katalogiem planów) | — | nie zgłaszaj publicznie; formularz prywatny z README → [Troubleshooting and reporting a bug](README.md#troubleshooting-and-reporting-a-bug) |
