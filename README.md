# Opóźnienia pojazdów w Gdańsku

Dane do pracy inżynierskiej o planowaniu dostaw z kontrolą ryzyka opóźnień.

Co ok. 15 minut GitHub Actions pobiera prognozy odjazdów i zapisuje jeden wiersz na pojazd: jego najbliższy odjazd i opóźnienie w sekundach. Pliki trafiają do `dane/RRRR-MM-DD/`. Wszystkie czasy są w UTC.

| Kolumna | Znaczenie |
|---|---|
| `pobrano_utc` | czas pobrania |
| `przystanek` | identyfikator słupka |
| `linia`, `kurs`, `pojazd` | linia, identyfikator kursu i pojazdu |
| `start_kursu_utc` | planowy początek kursu |
| `plan_utc`, `prognoza_utc` | odjazd według rozkładu i według prognozy |
| `opoznienie_s` | opóźnienie w sekundach, ujemne oznacza przyspieszenie |
| `pierwszy_przystanek` | 1, jeśli to początek kursu |

## Ograniczenia

- Opóźnienie jest prognozą systemu, a nie pomiarem po fakcie.
- Na pierwszym przystanku opóźnienie bywa bliskie zera, bo kurs dopiero rusza. W analizie licz te wiersze osobno.
- To autobusy i tramwaje, a nie auta dostawcze: mają rozkład, przystanki i miejscami własne pasy lub tory.
- GitHub może opóźnić lub pominąć pojedyncze uruchomienia, więc używaj kolumny `pobrano_utc`, a nie zakładaj równych odstępów.

Źródło: Zarząd Transportu Miejskiego w Gdańsku, http://www.ztm.gda.pl/otwarty_ztm ([zbiór danych](https://ckan.multimediagdansk.pl/dataset/tristar)), licencja Creative Commons Attribution. Datę wytworzenia i pozyskania danych podają kolumna `pobrano_utc` i nazwa folderu.
