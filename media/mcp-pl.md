# Bot się pożegnał. Gdzie jest zwrot?

[Obejrzyj po polsku](https://cdn.jsdelivr.net/gh/hculap/claude-certified-architect-practice-exam@media-cert-coach/media/cert-coach-mcp-pl.mp4) · [English](mcp-en.md) · [Podłącz bezpłatny serwer MCP](https://szymonpaluch.com/pl/certified-ai-consultant-program/mcp)

Agent obsługi klienta pisze „Daj znać, jeśli mogę jeszcze w czymś pomóc”. Aplikacja uznaje tę frazę za koniec rozmowy. Narzędzie do zwrotów nadal czeka na wywołanie. Pieniądze nie trafiają do klienta.

**Co ma sterować pętlą agenta?**

- **A** · Pole `stop_reason` z odpowiedzi API.
- **B** · Dłuższa lista pożegnań.
- **C** · Limit iteracji i liczba kolejnych odpowiedzi z samym tekstem.
- **D** · Klasyfikator intencji każdej wypowiedzi.

<details>
<summary>Sprawdź odpowiedź</summary>

**A.** W tej samej odpowiedzi modelu mogą się pojawić pożegnanie i żądanie wywołania narzędzia. Dłuższa lista pożegnań tego nie wychwyci. Limit iteracji pomoże przerwać zapętlony proces, ale nie powie aplikacji, co czeka na wykonanie.

W tym przykładzie pole `stop_reason` ma wartość `tool_use`. Aplikacja sprawdza żądanie i uprawnienia, wykonuje dozwoloną operację i przekazuje `tool_result` w kolejnej turze. Dopiero wynik z narzędzia mówi, czy zwrot się udał.

[Dokumentacja pola stop_reason w Messages API](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)

</details>

## Przećwicz inne pytanie w czacie

[Podłącz serwer](https://szymonpaluch.com/pl/certified-ai-consultant-program/mcp) pod adresem `https://szymonpaluch.com/mcp`. Potem wyślij w czacie taką prośbę.

> Zrób mi quiz z Architect przez practice_set. Tłumacz na polski. Zaczekaj na moje odpowiedzi, potem użyj check_answers.

Przy ustawionym języku polskim serwer zwraca pytania i wyjaśnienia po angielsku. Dlatego proszę asystenta o tłumaczenie.

Pierwsze narzędzie zwraca pytania bez klucza. Drugie otrzymuje Twoje odpowiedzi do zdalnego sprawdzenia i wyjaśnia wybory. W podsumowaniu quizu może się pojawić link do opcjonalnego płatnego programu autora.

Jeśli wolisz zapisywać postępy w pliku lokalnym, [zainstaluj skill Cert Coach](https://szymonpaluch.com/pl/certified-ai-consultant-program/skill). [Nagranie powtórki w skillu](https://cdn.jsdelivr.net/gh/hculap/claude-certified-architect-practice-exam@media-cert-coach/media/cert-coach-review.mp4) jest po angielsku.

Skrót i tłumaczenie [autorskiego pytania ćwiczeniowego Szymona Palucha](https://github.com/hculap/claude-certified-architect-practice-exam/blob/v1.0.1/questions/ccar-f.md#question-1). Film pokazuje lokalne odtworzenie przykładu z wybranym pytaniem i przykładową odpowiedzią. W czacie możesz dostać inne pytanie. To nieoficjalny materiał niezależny od Anthropic, przygotowany z pomocą AI.

