<!-- tt:gen:start discord -->
**Podatek tokenowy — replikacja dla polskich modeli + agregat (unikalne tokenizery: 52, języki: 25)**

• Polski tekst to średnio 2,44 tokenu na słowo, czyli średnio 1,72× tyle co angielski (średnia ilorazów dla 52 tokenizerów; iloraz średnich 2,44/1,57 = 1,55; miejsce 11 z 25 języków). Rozrzut między tokenizerami jest duży: od 1,46 (polish-gpt2) do 4,40 (Konrad 456).
• Najmniej tokenów na słowo wymagają: angielski (1,57), hiszpański (1,85), francuski (1,95). Najwięcej: bułgarski (4,00), ukraiński (4,63), grecki (5,47).
• Po rodzinach językowych (ile razy więcej tokenów na słowo niż angielski): romańskie 1,33×, germańskie 1,39×, celtyckie 1,76×, słowiańskie 2,05×, ugrofińskie 2,24×, bałtyckie 2,27×, semickie 2,41×, grecki 3,40×.
• Najlepsze tokenizery dla polskiego: polish-gpt2 (1,46), APT3 1B (Azurro) (1,51), SlayerLab Polish BPE 32k (1,57); najsłabsze: GPT-2 (3,73), Slayer149 (3,84), Konrad 456 (4,40).
• Tokenizery polskich modeli: średnio 2,36 tok./słowo po polsku; pozostałe: 2,48.
• Wielkość słownika a polski: korelacja rang Spearmana −0,18 (dla angielskiego −0,66). Wartość ujemna = większy słownik, mniej tokenów.

Kalibracja z danymi z pracy: średnio 0,014 tok./słowo różnicy.
Raport i kod: https://github.com/adgr3/tokenizer-tax-pl · dane: https://huggingface.co/datasets/adegier/tokenizer-fertility-pl
<!-- tt:gen:end discord -->
