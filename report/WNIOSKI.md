### Co z tego wynika

*To wnioski autora na podstawie liczb z raportu, nie osobny pomiar.*

Na jedno słowo polski tekst daje średnio 1,72× tyle tokenów co angielski; ten sam tekst (SIB-200) po polsku ma ok. 1,55× więcej tokenów, bo ma mniej słów. 1,72 to średnia ilorazów dla 52 tokenizerów; iloraz średnich (2,44 wobec 1,57 tokenu na słowo) też zaokrągla się do 1,55, ale to inna wielkość: liczona na słowo, a nie na tym samym tekście. To więcej niż w językach
romańskich i germańskich, ale mniej niż w bałtyckich, ugrofińskich czy w greckim. Przy wyborze modelu do polskich
zastosowań bardziej liczy się to, na czym tokenizer był uczony, niż wielkość słownika: najoszczędniejsze są tokenizery
uczone na polskim (polish-gpt2 1,46, APT3 1,51, Bielik 4.5B v3 1,63, Slayer1B 1,66) przy słowniku ok. 32–50 tys.,
a wielkość słownika słabo wiąże się z wynikiem dla polskiego (korelacja −0,18 wobec −0,66 dla angielskiego). Nie każdy
„polski” model ma jednak polski tokenizer: Bielik 11B v3 i PLLuM 8x7B (2,95), Llama-PLLuM 8B (2,61) i PLLuM 12B (2,22)
dziedziczą tokenizer modelu bazowego. Tokenizery uczone tylko na polskim wygrywają po polsku, ale wyraźnie przegrywają
w innych językach, dlatego ranking dla polskiego najsłabiej zgadza się z rankingami pozostałych języków (to samo podbija
średnie innych języków w agregacie). Dla kosztu API: w tej próbie Grok 4.1 Fast koduje polski najoszczędniej (1,86),
a Claude Haiku 5.5 zużywa najwięcej tokenów (3,46 na słowo), czyli ten sam polski tekst to u Claude'a
prawie dwa razy więcej tokenów; po uwzględnieniu ceny najtańszy na 1000 polskich słów jest Doubao Seed 2.0 Mini (0,000068 USD).

### Grok 4.7 a Grok 4.1 Fast

*Dodatkowy test na prośbę autora; wyjątek od limitu ceny 0,20 USD/1 mln tokenów (Grok 4.7 kosztuje 2,00 USD).
Grok 4.7 mierzony na 1 bloku na język (angielski na 5 bloków, hiszpański na 4), więc dokładność jest mniejsza niż dla 4.1 Fast.*

Na tych samych blokach tekstu Grok 4.7 koduje angielski i hiszpański prawie tak samo jak Grok 4.1 Fast (różnica
surowych liczb tokenów jest stała i wynika z innego szablonu czatu: 4 wobec 168 tokenów narzutu). W innych językach
różnica się zmienia: po polsku Grok 4.7 zużywa ok. 10% więcej tokenów (2,07 wobec 1,88 na tym samym bloku), po czesku
i bułgarsku wyraźnie mniej. To znaczy, że xAI zmieniło tokenizer między generacjami, a dla polskiego nowa wersja jest
nieco mniej oszczędna. Razem z dziesięciokrotnie wyższą ceną 1000 polskich słów kosztuje w Grok 4.7 0,0041 USD,
a w Grok 4.1 Fast 0,00037 USD.

### Modele przez API, których nie zmierzono

- Gemini Pro (AIHubMix): „model cannot be served” — innego Gemini z ceną wejścia ≤ 0,20 USD/1 mln tokenów nie ma.
- ERNIE X1 Turbo (brak dostępu, HTTP 401) i ERNIE 4.5 Turbo (model offline) — rodzina ERNIE bez wyniku.
- Jev (model decyzyjny): HTTP 404 przez `chat/completions` — zgodnie z regułą pominięty.
- Darmowe modele AIHubMix (Cohere North Mini, Kimi K3, dots.3, Flint, Xing 4.0): wyczerpany dzienny limit darmowych
  zapytań (North: 92 ze 126 zapytań); skrypt dokończy je kolejnego dnia.
- OpenRouter: Inkling (Thinking Machines) dostępny tylko w aplikacjach agentowych (HTTP 403); darmowe modele kontrolne
  (Gemma 4, LFM2.5) chwilowo przeciążone u dostawców (HTTP 429) — do ponowienia kolejnego dnia.
- Amazon Nova: brak w katalogu AIHubMix.
