from flask import Flask, render_template, jsonify
import requests
import itertools
from datetime import datetime
import os
import pandas as pd

app = Flask(__name__)

# ================= CONFIGURAÇÃO =================
API_KEY = "ECOLHA_SUA_CHAVE"
REGION = "eu"
LUCRO_MINIMO = 2
BANCA = 100
TOP_N = 20

# --- MERCADOS ---
MARKET = "h2h"

# --- LIGAS ---
CASAS_BRASILEIRAS = [
    "KBET","LAGUNA","NOSSABET","DEFY","BETCAIXA","MEGABET","XBET CAIXA",
    "BAÚ BINGO","BET DO MILHÃO","JOGA LIMPO","ENERGIA","MMA","BETVIP","PAPIGAMES",
    "ESPORTIVAVIP","CBESPORTES","DONOSDABOLA","VERTBET","CGG","FANBIT","PIXBET","FLABET",
    "BET DA SORTE","ESPORTE 365","BET AKI","JOGO DE OURO","MCGAMES","PLAY","MONTECARLOS",
    "LUCK.BET","1 PRA 1","STARTBET MERIDIAN","PIN","MULTIBET","RICOBET","BRXBET","APOSTA1",
    "APOSTAMAX","AVIAOBET","BATEU BET","ESPORTIVA BET","A247","HILGARDO","HILGARDO GAMING",
    "VERSUSBET","VS - VERSUS","BETCOPA","BRASIL DA SORTE","FYBET","BET4","APOSTA BET",
    "FAZ O BET","BLAZE","JONBET","BETWARRIOR","BET GORILLAS","BET BUFFALOS","BET FALCONS",
    "BRAVO","TRADICIONAL","APOSTATUDO","BETFAST","FAZ1BET","TIVOBET","BRAZINO777","IJOGO",
    "FOGO777","P9 9F","6R","BET.APP","BR4BET","GOL DE BET","LOTOGREEN","BACANAPLAY",
    "PLAYUZU","APOSTOU","B1 BET","BRBET","REALS","UX","BINGO","BETSSON","BIG","APOSTAR",
    "CAESARS","BET.BET","DONALDBET","BULLSBET","JOGÃO","JOGOS","LÍDERBET","GERALBET",
    "B2XBET","UPBETBR","9D","WJCASINO","7K","CASSINO","VERA","HIPERBET","ESTRELABET","VUPI",
    "UPBET","ANA GAMING","LOGAME","SEVENX GAMING","REALS BRASIL","BIG BRAZIL","BET.BET SOLUÇÕES",
    "SKILL ON NET","BETBR LOTERIAS","SABIA ADMINACAO","GAMEWIZ BRASIL","F12.BET","LUVA.BET",
    "BRASIL.BET","BANDBET","MEGAPOSTA","RIVALO","STAKE","GINGABET","QGBET","VIVASORTE",
    "AFUN","AI","6Z","SORTENABET","BETOU","BETFUSION","SORTE ONLINE","LOTTOLAND","TIGER",
    "PQ777","5G","BETESPORTE","LANCE DE SORTE","SUPREMABET","MAXIMABET","ULTRABET",
    "CASA DE APOSTAS","BET SUL","JOGO ONLINE","VBET","VIVARO","SEUBET","H2 BET","4WIN",
    "4PLAY","PAGOL","APOSTA GANHA","LUCKY GAMING","SC OPERATING","H2 LICENSED","CDA GAMING",
    "BETESPORTE APOSTAS","SUPREMA BET","BETSPEED","F12 DO BRASIL","LEVANTE BRASIL",
    "SORTENABET GAMING","JOGO PRINCIPAL","BRILLIANT GAMING","BET365","NOVIBET","BETFAIR",
    "SPORTINGBET","BETBOO","BETANO","ESPORTES DA SORTE","ONABET","LOTTU","SPIN","OLEYBET",
    "BETPARK","BETBOOM","PINNACLE","MATCHBOOK","BETESPECIAL","BOLSA DE APOSTA","FULLTBET",
    "BETBRA","ALFA.BET","ARENAPLUS","GAMEPLUS","BINGOPLUS","BETMGM","MGM","SEGURO BET",
    "KING PANDA","7GAMES","BETÃO","R7","SPORTYBET","GALERA.BET","KTO","BETNACIONAL",
    "REI DO PITACO","PITACO","RdP","LINDAU GAMING","OIG GAMING","BOA LION","DIGIPLUS BRAZIL",
    "MMD TECNOLOGIA","ESPORTES GAMING","VENTMEAR BRASIL","SUPERBET","MAGICJACKPOT"
]
LEAGUES = ["soccer_brazil_campeonato",
    "soccer_epl",
    "soccer_spain_la_liga",
    "soccer_italy_serie_a",
    "soccer_germany_bundesliga",
    "soccer_france_ligue_one"]

# Pastas
BACKUP_DIR = "backups"
os.makedirs(BACKUP_DIR, exist_ok=True)

# Funções
def calcular_surebet(odds, banca=BANCA):
    soma = sum(1/o for o in odds)
    if soma < 1:
        lucro_percentual = (1 - soma) * 100
        apostas = [(banca * (1/o) / soma) for o in odds]
        return lucro_percentual, apostas
    return None, None

def buscar_odds_ligas():
    resultados_totais = []
    for league in LEAGUES:
        try:
            url = f"https://api.the-odds-api.com/v4/sports/{league}/odds/?apiKey={API_KEY}&regions={REGION}&markets={MARKET}"
            resp = requests.get(url, timeout=10)
            if resp.status_code != 200:
                continue
            dados = resp.json()
            for jogo in dados:
                jogo_nome = f"{jogo.get('home_team','???')} vs {jogo.get('away_team','???')}"
                casas = {}
                for book in jogo.get("bookmakers",[]):
                    title = book.get("title")
                    if title not in CASAS_BRASILEIRAS:
                        continue
                    mercados = book.get("markets",[])
                    if not mercados:
                        continue
                    odds = [m['price'] for m in mercados[0].get('outcomes',[])]
                    url_book = book.get("url","")
                    casas[title] = {"odds": odds, "url": url_book}
                if not casas:
                    continue
                for combo_casas in itertools.product(*casas.items()):
                    nomes_casas, odds_combo_dict = zip(*combo_casas)
                    odds_combo = [o["odds"][0] for o in odds_combo_dict]
                    urls_combo = {n: o["url"] for n,o in zip(nomes_casas, odds_combo_dict)}
                    lucro, apostas = calcular_surebet(odds_combo, banca=BANCA)
                    if lucro and lucro >= LUCRO_MINIMO:
                        resultados_totais.append({
                            "market":MARKET,
                            "Esporte":league,
                            "Jogo":jogo_nome,
                            "books":nomes_casas,
                            "odds": odds_combo,
                            "stakes":[round(a,2) for a in apostas],
                            "urls": urls_combo,
                            "profit_pct":round(lucro,2),
                            "event":jogo_nome
                        })
        except:
            continue
    return sorted(resultados_totais, key=lambda x:x["profit_pct"], reverse=True)[:TOP_N]

# Rota principal
@app.route("/")
def index():
    return render_template("index.html")

# Rota API para JS
@app.route("/api/surebets")
def api_surebets():
    resultados = buscar_odds_ligas()
    return jsonify(resultados)

# Rodar servidor
if __name__=="__main__":
    app.run(debug=True)
