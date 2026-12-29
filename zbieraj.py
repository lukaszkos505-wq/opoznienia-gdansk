"""Zapisuje migawkę opóźnień pojazdów ZTM Gdańsk: jeden wiersz na pojazd.

Źródło: Otwarte dane ZTM w Gdańsku, licencja Creative Commons Attribution.
Uruchomienie: python zbieraj.py
"""
import csv
import gzip
import json
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

URL = "https://ckan2.multimediagdansk.pl/departures"
KOLUMNY = ["pobrano_utc", "przystanek", "linia", "kurs", "pojazd", "start_kursu_utc",
           "plan_utc", "prognoza_utc", "opoznienie_s", "pierwszy_przystanek"]


def na_czas(tekst):
    return datetime.fromisoformat(tekst.replace("Z", "+00:00"))


def pobierz(proby=3):
    zapytanie = urllib.request.Request(URL, headers={"User-Agent": "opoznienia-gdansk (praca inzynierska)"})
    for nr in range(proby):
        try:
            with urllib.request.urlopen(zapytanie, timeout=60) as odp:
                return json.load(odp)
        except (OSError, ValueError):
            if nr == proby - 1:
                raise
            time.sleep(15)


def wybierz(dane, teraz):
    """Dla każdego pojazdu zostawia najbliższy odjazd z prognozą na żywo."""
    najblizsze = {}
    for przystanek, wpis in dane.items():
        if not isinstance(wpis, dict):
            continue
        for o in wpis.get("departures") or []:
            if o.get("status") != "REALTIME" or o.get("delayInSeconds") is None or not o.get("vehicleId"):
                continue
            prognoza, plan = na_czas(o["estimatedTime"]), na_czas(o["theoreticalTime"])
            # Stare prognozy i pojazdy, które ruszą dopiero za długi czas, pomijamy.
            if not teraz - timedelta(minutes=2) <= prognoza <= teraz + timedelta(minutes=15):
                continue
            klucz = (prognoza, plan)
            if o["vehicleId"] in najblizsze and najblizsze[o["vehicleId"]][0] <= klucz:
                continue
            pierwszy = int(o["theoreticalTime"] == o.get("scheduledTripStartTime"))
            najblizsze[o["vehicleId"]] = (klucz, [
                teraz.strftime("%Y-%m-%dT%H:%M:%SZ"), przystanek, o.get("routeShortName"), o.get("trip"),
                o["vehicleId"], o.get("scheduledTripStartTime"), o["theoreticalTime"], o["estimatedTime"],
                o["delayInSeconds"], pierwszy])
    return [wiersz for _, wiersz in najblizsze.values()]


def main():
    teraz = datetime.now(timezone.utc)
    dane = pobierz()
    wiersze = wybierz(dane, teraz)
    if not wiersze:
        print("Brak pojazdów z prognozą na żywo, nic nie zapisuję.")
        return
    plik = Path("dane") / teraz.strftime("%Y-%m-%d") / (teraz.strftime("%H%M%S") + ".csv.gz")
    plik.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(plik, "wt", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(KOLUMNY)
        w.writerows(wiersze)
    print(f"{plik}: {len(wiersze)} pojazdów")


if __name__ == "__main__":
    main()
