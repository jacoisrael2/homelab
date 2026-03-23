#!/usr/bin/env python3
"""
Seed script — Europa-2026: Peregrinação Cristã
Israel & Francisca Pinheiro · 8 Abr – 5 Mai 2026
Popula a trip completa via API REST do TravelLog.
"""

import requests
import sys

BASE = "http://10.98.110.162:8000/api"


def post(path, body):
    r = requests.post(f"{BASE}{path}", json=body)
    if not r.ok:
        print(f"ERRO {r.status_code} em POST {path}: {r.text[:300]}")
        sys.exit(1)
    return r.json()


def put(path, body):
    r = requests.put(f"{BASE}{path}", json=body)
    if not r.ok:
        print(f"ERRO {r.status_code} em PUT {path}: {r.text[:300]}")
    return r.json()


# ─── 1. TRIP ────────────────────────────────────────────────────────────────
print("Criando trip...")
trip = post("/trips", {
    "name": "Europa-2026 — Peregrinação Cristã",
    "description": (
        "Peregrinação cristã e turismo cultural de 29 dias pela Europa. "
        "Roteiro: Lisboa → Roma → Assis → Florença → Pádua → Veneza/Mestre → "
        "Bérgamo → Paris → Lisboa → Fátima. "
        "Viajantes: Israel Andrade Pinheiro e Francisca Santiago dos Santos."
    ),
    "start_date": "2026-04-08",
    "end_date": "2026-05-05",
    "total_budget": 4000.00,
    "base_currency_code": "EUR",
})
trip_id = trip["id"]
print(f"  → Trip criada: {trip_id}")

# ─── 2. BUDGET ALLOCATIONS ──────────────────────────────────────────────────
print("Configurando orçamentos por moeda...")
post(f"/trips/{trip_id}/budgets", {"currency_code": "EUR", "amount": 4000.00})
post(f"/trips/{trip_id}/budgets", {"currency_code": "USD", "amount": 1500.00})
post(f"/trips/{trip_id}/budgets", {"currency_code": "BRL", "amount": 10000.00})
print("  → EUR €4.000 (Wise - primário), USD $1.500 (Kast - reserva), BRL R$10.000 (emergência)")

# ─── 3. DESTINOS ────────────────────────────────────────────────────────────
print("Criando destinos...")

def dest(city, country, arrival, departure, hotel=None, address=None,
         checkin=None, checkin_time=None, checkout=None, checkout_time=None,
         confirmation=None, price=None, currency="EUR", transport=None,
         notes=None, lat=None, lon=None, sort=0):
    return post(f"/trips/{trip_id}/destinations", {
        "city": city, "country": country,
        "arrival_date": arrival, "departure_date": departure,
        "accommodation_name": hotel, "accommodation_address": address,
        "accommodation_checkin_date": checkin, "accommodation_checkin_time": checkin_time,
        "accommodation_checkout_date": checkout, "accommodation_checkout_time": checkout_time,
        "accommodation_confirmation": confirmation,
        "accommodation_price": price, "accommodation_currency": currency,
        "transport_type": transport, "notes": notes,
        "latitude": lat, "longitude": lon,
        "status": "upcoming", "sort_order": sort,
    })

d_lisbon = dest(
    "Lisboa", "Portugal", "2026-04-08", "2026-04-11",
    hotel="The Bridge — Quarto Deluxe com Varanda, Alcântara",
    address="Alcântara, Lisboa, Portugal",
    checkin="2026-04-08", checkin_time="15:00",
    checkout="2026-04-11", checkout_time="11:00",
    confirmation="6198.922.815 · PIN 5317",
    price=206.25, currency="EUR", transport="Voo",
    notes="Tel: +351 961 940 386 | Café da manhã NÃO incluso | Cancelamento gratuito até 4 Abr | Ativar Lisboa Card 72h apenas às ~15:00 do dia 8 (NÃO no aeroporto). Válido até ~15:00 de 11 Abr.",
    lat=38.6979, lon=-9.1760, sort=1,
)

d_rome = dest(
    "Roma", "Itália", "2026-04-12", "2026-04-17",
    hotel="Terminal Guest House 2 — Quarto Econômico, Via Milazzo 22",
    address="Via Milazzo 22, Roma, Itália (próximo à Termini)",
    checkin="2026-04-12", checkin_time="13:00",
    checkout="2026-04-17", checkout_time="11:00",
    confirmation="5653.974.605 · PIN 0066",
    price=312.00, currency="EUR", transport="Voo Ryanair FR9904",
    notes="⚠️ LIGAR ANTES DE 11 ABR: +39 393 606 4301 — chegada meia-noite! | PRÉ-PAGAMENTO TOTAL €312 até 5 ABR via Wise | Cancelamento gratuito até 4 Abr | Ônibus Terravision FCO→Termini €6 (sem Leonardo Express após 23:30)",
    lat=41.9028, lon=12.4964, sort=2,
)

d_assisi = dest(
    "Assis", "Itália", "2026-04-17", "2026-04-19",
    hotel="Sogni d'Assisi — Triplo com Banheiro Privativo, Via San Benedetto 15",
    address="Via San Benedetto 15, Assis, Itália",
    checkin="2026-04-17", checkin_time="11:00",
    checkout="2026-04-19", checkout_time="08:00",
    confirmation="5579.449.691 · PIN 6029",
    price=156.00, currency="EUR", transport="Trem (mudança em Foligno)",
    notes="Tel: +39 339 618 9891 | Café da manhã INCLUSO | PRÉ-PAGAMENTO 1ª noite €78 até 12 ABR | Cancelamento gratuito até 11 Abr | Trem Roma→Assis ~€20 (trenitalia.it)",
    lat=43.0697, lon=12.6197, sort=3,
)

d_florence = dest(
    "Florença", "Itália", "2026-04-19", "2026-04-21",
    hotel="AUTO PARK Hotel — Quarto Duplo, Via Lippi e Macia 22, Novoli",
    address="Via Lippi e Macia 22, Novoli, Florença, Itália",
    checkin="2026-04-19", checkin_time="14:00",
    checkout="2026-04-21", checkout_time="07:00",
    confirmation="5581.629.051 · PIN 8039",
    price=199.50, currency="EUR", transport="Trem (mudança em Terontola)",
    notes="Tel: +39 055 431771 | Café da manhã INCLUSO | Cancelamento gratuito até 17 Abr | Hotel fica no bairro Novoli (4km do centro) — usar Bonde T2 da estação SMN → parada Novoli (~€1,70). NÃO é acessível a pé do centro.",
    lat=43.7696, lon=11.2558, sort=4,
)

d_padua = dest(
    "Pádua", "Itália", "2026-04-21", "2026-04-23",
    hotel="Hotel Sagittario — Quarto Duplo Clássico, Via Giovanni Randaccio 6",
    address="Via Giovanni Randaccio 6, Pádua, Itália",
    checkin="2026-04-21", checkin_time="14:30",
    checkout="2026-04-23", checkout_time="05:00",
    confirmation="6242.666.164 · PIN 8241",
    price=166.00, currency="EUR", transport="Frecciarossa (direto, 1h)",
    notes="Tel: +39 049 725877 | Café da manhã INCLUSO | Cancelamento gratuito até 19 Abr | ⚠️ RESERVAR Cappella degli Scrovegni OBRIGATORIAMENTE em bookingpadova.it ANTES DA VIAGEM",
    lat=45.4064, lon=11.8768, sort=5,
)

d_mestre = dest(
    "Mestre/Veneza", "Itália", "2026-04-23", "2026-04-25",
    hotel="a&o Hostel Venezia Mestre — Quarto Twin, Via Ca Marcello 19",
    address="Via Ca Marcello 19, Mestre, Veneza, Itália",
    checkin="2026-04-23", checkin_time="15:00",
    checkout="2026-04-25", checkout_time="10:00",
    confirmation="5961.426.926 · PIN 7809",
    price=232.14, currency="EUR", transport="Trem regional (30 min de Pádua)",
    notes="Tel: +39 041 884 0990 | Café da manhã INCLUSO | Cancelamento gratuito até 21 Abr | Base econômica para Veneza. Trem Mestre↔Veneza: 10 min, €1,50/trajeto. ⚠️ €232 pode ser alto para hostel — considerar renegociação antes de 21 Abr.",
    lat=45.4874, lon=12.2376, sort=6,
)

d_bergamo = dest(
    "Bérgamo", "Itália", "2026-04-25", "2026-04-28",
    hotel="Stop & Sleep — Quarto Quadruplo Banheiro Compartilhado, Via G.G. Paglia 19",
    address="Via G.G. Paglia 19, Bérgamo, Itália",
    checkin="2026-04-25", checkin_time="14:00",
    checkout="2026-04-28", checkout_time="12:00",
    confirmation="11869858321515927189 · PIN 024380",
    price=274.00, currency="EUR", transport="Trem via Milão (~2,5h)",
    notes="Tel: +39 351 815 5595 | Café da manhã NÃO incluso | ✅ JÁ PAGO em BRL (R$1.427,33) — FORA DO ORÇAMENTO WISE | Cancelamento gratuito até 17 Abr | 25 ABR = Dia da Libertação italiana (feriado) | ⏰ DIA 27: ALARME 05:00 — trem Bérgamo→Milão 05:40 para excursão Bernina",
    lat=45.6983, lon=9.6773, sort=7,
)

d_paris = dest(
    "Paris", "França", "2026-04-28", "2026-05-01",
    hotel="HotelF1 Saint Ouen Marché aux Puces — Quarto Tandem",
    address="29 rue du docteur Babinski, Saint-Ouen, Paris, França",
    checkin="2026-04-28", checkin_time="14:00",
    checkout="2026-05-01", checkout_time="10:00",
    confirmation="5465.373.002 · PIN 3507",
    price=243.30, currency="EUR", transport="Voo Ryanair FR3501 BGY→BVA + ônibus Beauvais→Paris",
    notes="Tel: +33 1 49 21 90 75 | Café da manhã INCLUSO | Cancelamento gratuito até 27 Abr | Metrô Linha 13 → Saint-Ouen (20 min ao Notre Dame, 25 min à Torre Eiffel) | 1 Mai = Dia do Trabalho francês — alguns museus fechados",
    lat=48.9306, lon=2.3300, sort=8,
)

d_lisbon2 = dest(
    "Lisboa (retorno)", "Portugal", "2026-05-01", "2026-05-03",
    hotel="Hospedaria TBD — região Intendente/Mouraria/Arroios",
    address="Intendente / Mouraria / Arroios, Lisboa, Portugal",
    checkin="2026-05-01", checkin_time="17:30",
    checkout="2026-05-03", checkout_time="10:00",
    confirmation="A reservar",
    price=90.00, currency="EUR", transport="Voo Ryanair FR1084 BVA→LIS",
    notes="Orçamento estimado ~€45/noite | Ligar para Santuário de Fátima (+351 249 539 600) para hospedaria | Metrô Linha Verde do aeroporto → acomodação (€1,65)",
    lat=38.7167, lon=-9.1333, sort=9,
)

d_fatima = dest(
    "Fátima", "Portugal", "2026-05-03", "2026-05-05",
    hotel="Hospedaria do Santuário (opcional)",
    address="Santuário de Fátima, Fátima, Portugal",
    checkin="2026-05-03", checkin_time="09:00",
    checkout="2026-05-04", checkout_time="10:00",
    confirmation="Reservar: +351 249 539 600",
    price=40.00, currency="EUR", transport="Ônibus Rede Expressos (Terminal Sete Rios, 1h40)",
    notes="Ônibus ida+volta 2 pessoas ~€52 | Missa 10:00 no Santuário | Retorno ~17:00 → Lisboa ~18:40 | Voo de retorno ao Brasil: 5 Mai",
    lat=39.6336, lon=-8.6740, sort=10,
)

dest_ids = {
    "lisboa": d_lisbon["id"],
    "roma": d_rome["id"],
    "assis": d_assisi["id"],
    "florenca": d_florence["id"],
    "padua": d_padua["id"],
    "mestre": d_mestre["id"],
    "bergamo": d_bergamo["id"],
    "paris": d_paris["id"],
    "lisboa2": d_lisbon2["id"],
    "fatima": d_fatima["id"],
}
print(f"  → {len(dest_ids)} destinos criados")

# ─── 4. DESPESAS COMPROMETIDAS ───────────────────────────────────────────────
print("Criando despesas comprometidas (pré-pagas e pendentes)...")

def committed(name, category, amount, currency, amount_eur, due_date, destination,
              confirmation=None, payment_method="wise", notes=None, status="pending"):
    return post(f"/trips/{trip_id}/committed-expenses", {
        "name": name, "category": category,
        "amount": amount, "currency_code": currency,
        "amount_in_base": amount_eur,
        "due_date": due_date, "destination": destination,
        "confirmation_code": confirmation,
        "payment_method": payment_method,
        "notes": notes, "status": status,
    })

# Voos pré-pagos (fora do orçamento Wise de €4.000 — pagos antecipadamente)
committed(
    "Voo Ryanair FR9904: Lisboa LIS → Roma FCO",
    "flight", 259.57, "EUR", 259.57,
    "2026-04-11", "Lisboa → Roma",
    confirmation="F1QK6A",
    payment_method="cartão_pré_pago",
    notes="⚠️ FORA DO ORÇAMENTO WISE — pré-pago. Partida 20:35, chegada Roma 00:35 (+1 dia). "
          "Ônibus Terravision FCO→Termini €6 (sem Leonardo Express após 23:30). LIGAR para hotel +39 393 606 4301 antes de 11 Abr.",
    status="charged",
)

committed(
    "Voo Ryanair FR3501: Bérgamo BGY → Paris Beauvais BVA",
    "flight", 115.52, "EUR", 115.52,
    "2026-04-28", "Bérgamo → Paris",
    confirmation="T3NDWQ",
    payment_method="cartão_pré_pago",
    notes="⚠️ FORA DO ORÇAMENTO WISE — pré-pago. Partida 16:25, chegada BVA 18:00. "
          "Ônibus Beauvais→Paris Porte Maillot €17–20 (beauvaisbus.com). Metrô Linha 13 → Saint-Ouen.",
    status="charged",
)

committed(
    "Voo Ryanair FR1084: Paris Beauvais BVA → Lisboa LIS",
    "flight", 265.83, "EUR", 265.83,
    "2026-05-01", "Paris → Lisboa",
    confirmation="BU214Z",
    payment_method="cartão_pré_pago",
    notes="⚠️ FORA DO ORÇAMENTO WISE — pré-pago. Partida 15:55, chegada Lisboa 17:30. "
          "Sair do hotel às 10:00, ônibus Porte Maillot ~13:30. 1 Mai = Feriado francês.",
    status="charged",
)

# Hotel Bérgamo — pago em BRL (FORA do orçamento Wise)
committed(
    "Hotel Stop & Sleep Bérgamo (3 noites, 25–28 Abr) — PAGO EM BRL",
    "accommodation", 1427.33, "BRL", 274.00,
    "2026-04-25", "Bérgamo",
    confirmation="11869858321515927189",
    payment_method="BRL (cartão — FORA do orçamento Wise)",
    notes="✅ JÁ PAGO — R$1.427,33 em BRL. NÃO descontar do saldo Wise. "
          "Equivalente a ≈€274. Cancelamento gratuito até 17 Abr.",
    status="charged",
)

# Bernina — auto-cobrança em 24 Abr no Visa 6601 (diferente do Wise)
committed(
    "Excursão Trem Bernina / São Moritz — dia inteiro nos Alpes Suíços",
    "activity", 327.78, "USD", 303.00,
    "2026-04-27", "Bérgamo → Milão → Alpes",
    confirmation="GYGN6B95254X",
    payment_method="Visa ●●●● 6601 (NÃO é o Wise)",
    notes="⚠️ Auto-cobrança $327,78 USD no Visa ●●●● 6601 em 24 ABR. "
          "Cancelamento gratuito até 26 ABR às 07:30. "
          "⏰ ALARME 05:00 em 27 ABR — trem Bérgamo→Milão 05:40, chegar no ponto de encontro às 07:15 "
          "(parada de ônibus próxima ao Hotel Excelsior Gallia, Milão). "
          "LEVAR PASSAPORTES (brasileiros precisam de passaporte para entrar na Suíça, não RG). "
          "Levar roupas quentes — altitude elevada fria mesmo em abril.",
    status="pending",
)

print("  → 5 despesas comprometidas criadas")

# ─── 5. RESERVAS ────────────────────────────────────────────────────────────
print("Criando reservas (voos + hotéis)...")

def reservation(dest_key, rtype, name, date_, time_=None, confirmation=None,
                amount=None, currency="EUR", card_charge=None, notes=None,
                location=None, address=None, status="BOOKED"):
    return post(f"/trips/{trip_id}/reservations", {
        "destination_id": dest_ids.get(dest_key),
        "type": rtype, "name": name,
        "location": location, "address": address,
        "date": date_, "time": time_,
        "confirmation_code": confirmation,
        "amount": amount, "currency_code": currency,
        "card_charge_date": card_charge,
        "notes": notes, "status": status,
    })

# Voos
reservation(None, "flight", "Ryanair FR9904 — Lisboa LIS → Roma FCO",
    "2026-04-11", "20:35", "F1QK6A", 259.57, "EUR",
    notes="Chegada Roma FCO 00:35 (+1 dia). Ônibus Terravision → Termini. PRÉ-PAGO.",
    location="Aeroporto Humberto Delgado, Lisboa → Aeroporto Fiumicino, Roma",
    status="BOOKED")

reservation(None, "flight", "Ryanair FR3501 — Bérgamo BGY → Paris Beauvais BVA",
    "2026-04-28", "16:25", "T3NDWQ", 115.52, "EUR",
    notes="Chegada Paris Beauvais 18:00. Ônibus → Paris Porte Maillot. PRÉ-PAGO.",
    location="Aeroporto Orio al Serio BGY → Aeroporto Beauvais BVA",
    status="BOOKED")

reservation(None, "flight", "Ryanair FR1084 — Paris Beauvais BVA → Lisboa LIS",
    "2026-05-01", "15:55", "BU214Z", 265.83, "EUR",
    notes="Chegada Lisboa 17:30. Metrô Linha Verde → acomodação. PRÉ-PAGO.",
    location="Aeroporto Beauvais BVA → Aeroporto Humberto Delgado, Lisboa",
    status="BOOKED")

# Hotéis
reservation("lisboa", "hotel", "The Bridge — Quarto Deluxe com Varanda, Alcântara",
    "2026-04-08", "15:00", "6198.922.815", 206.25, "EUR",
    notes="PIN 5317 | Tel: +351 961 940 386 | Saída 11:00 de 11 Abr | Cancelamento até 4 Abr",
    address="Alcântara, Lisboa, Portugal", status="BOOKED")

reservation("roma", "hotel", "Terminal Guest House 2 — Via Milazzo 22, Roma",
    "2026-04-12", "13:00", "5653.974.605", 312.00, "EUR",
    card_charge="2026-04-05",
    notes="PIN 0066 | Tel: +39 393 606 4301 | ⚠️ PRÉ-PAGO TOTAL €312 até 5 ABR | LIGAR antes de 11 Abr — chegada meia-noite | Cancelamento até 4 Abr",
    address="Via Milazzo 22, Roma", status="BOOKED")

reservation("assis", "hotel", "Sogni d'Assisi — Via San Benedetto 15",
    "2026-04-17", "11:00", "5579.449.691", 156.00, "EUR",
    card_charge="2026-04-12",
    notes="PIN 6029 | Tel: +39 339 618 9891 | PRÉ-PAGO 1ª noite €78 até 12 Abr | Café incluso | Cancelamento até 11 Abr",
    address="Via San Benedetto 15, Assis", status="BOOKED")

reservation("florenca", "hotel", "AUTO PARK Hotel — Via Lippi e Macia 22, Novoli, Florença",
    "2026-04-19", "14:00", "5581.629.051", 199.50, "EUR",
    notes="PIN 8039 | Tel: +39 055 431771 | Café incluso | Cancelamento até 17 Abr | Bonde T2 da SMN → Novoli",
    address="Via Lippi e Macia 22, Novoli, Florença", status="BOOKED")

reservation("padua", "hotel", "Hotel Sagittario — Via Giovanni Randaccio 6, Pádua",
    "2026-04-21", "14:30", "6242.666.164", 166.00, "EUR",
    notes="PIN 8241 | Tel: +39 049 725877 | Café incluso | Cancelamento até 19 Abr",
    address="Via Giovanni Randaccio 6, Pádua", status="BOOKED")

reservation("mestre", "hotel", "a&o Hostel Venezia Mestre — Via Ca Marcello 19",
    "2026-04-23", "15:00", "5961.426.926", 232.14, "EUR",
    notes="PIN 7809 | Tel: +39 041 884 0990 | Café incluso | Cancelamento até 21 Abr | Considerar renegociação",
    address="Via Ca Marcello 19, Mestre", status="BOOKED")

reservation("bergamo", "hotel", "Stop & Sleep — Via G.G. Paglia 19, Bérgamo — ✅ JÁ PAGO BRL",
    "2026-04-25", "14:00", "11869858321515927189", 274.00, "EUR",
    notes="PIN 024380 | Tel: +39 351 815 5595 | ✅ PAGO em BRL R$1.427,33 — FORA DO ORÇAMENTO WISE | Cancelamento até 17 Abr",
    address="Via G.G. Paglia 19, Bérgamo", status="BOOKED")

reservation("paris", "hotel", "HotelF1 Saint Ouen — 29 rue du docteur Babinski",
    "2026-04-28", "14:00", "5465.373.002", 243.30, "EUR",
    notes="PIN 3507 | Tel: +33 1 49 21 90 75 | Café incluso | Cancelamento até 27 Abr | Metrô Linha 13",
    address="29 rue du docteur Babinski, Saint-Ouen, Paris", status="BOOKED")

# Atividade Bernina
reservation("bergamo", "ticket", "Excursão Trem Bernina / São Moritz — Alpes Suíços (2 adultos)",
    "2026-04-27", "07:30", "GYGN6B95254X", 327.78, "USD",
    card_charge="2026-04-24",
    notes="⚠️ Auto-cobrança $327,78 no Visa ●●●● 6601 em 24 Abr. Cancelamento até 26 Abr 07:30. "
          "ALARME 05:00! Trem Bérgamo→Milão 05:40. Ponto: parada ônibus Hotel Excelsior Gallia, Milão. LEVAR PASSAPORTES.",
    location="Milão → Alpes Suíços → São Moritz → Tirano", status="BOOKED")

print("  → 12 reservas criadas")

# ─── 6. PLANOS DIÁRIOS E VISITAS ─────────────────────────────────────────────
print("Criando planos diários com roteiro completo...")

def plan(dest_key, date_, day_num, notes=None, transport_note=None, is_travel=False):
    return post(f"/destinations/{dest_ids[dest_key]}/daily-plans", {
        "plan_date": date_, "day_number": day_num,
        "notes": notes, "transport_note": transport_note,
        "is_travel_day": is_travel,
    })

def visit(plan_id, name, order, category=None, notes=None,
          ticket=False, price=None, currency="EUR",
          opening=None, closing=None, duration=None):
    return post(f"/daily-plans/{plan_id}/visits", {
        "name": name, "visit_order": order, "category": category,
        "ticket_required": ticket, "ticket_price": price,
        "ticket_currency": currency,
        "opening_time": opening, "closing_time": closing,
        "estimated_duration_minutes": duration, "notes": notes,
    })

# ── DIA 1 — 8 Abr — Lisboa ──────────────────────────────────────────────────
p = plan("lisboa", "2026-04-08", 1,
    notes="Manhã: compras de casaco para Francisca no LX Factory. Tarde: check-in e ativação do Lisboa Card às ~15:00 (NÃO no aeroporto). Belém à tarde.",
    transport_note="Deixar malas no hotel (drop autorizado antes das 15:00)")
visit(p["id"], "LX Factory — lojas de segunda mão e designers independentes", 1, "shopping",
    notes="Rua Rodrigues de Faria 103, 5 min do hotel. Casacos €10–35. Aberto seg–sex 10:00–20:00.",
    duration=90)
visit(p["id"], "Ativação do Lisboa Card 72h (2 cartões, ~€124 total)", 2, "logística",
    notes="⚠️ ATIVAR SOMENTE às ~15:00, depois do check-in e das compras — NÃO ativar no aeroporto. Válido até ~15:00 de 11 Abr.",
    duration=15)
visit(p["id"], "🙏 Igreja da Memória — oração de abertura da jornada", 3, "espiritual",
    notes="Próxima ao hotel. Entrada gratuita.", ticket=False, duration=30)
visit(p["id"], "🏛️ Padrão dos Descobrimentos — Lisboa Card GRÁTIS (normal €10/pp)", 4, "cultural",
    notes="10 min a pé do hotel. Lisboa Card gratuito.",
    ticket=True, price=0.0, opening="10:00", closing="18:00", duration=60)
visit(p["id"], "🏛️ Mosteiro dos Jerónimos — Lisboa Card GRÁTIS (normal €18/pp)", 5, "espiritual",
    notes="Se chegar antes das 17:30. Caso contrário, guardar para amanhã cedo.",
    ticket=True, price=0.0, opening="09:30", closing="17:30", duration=90)
visit(p["id"], "Jantar: tasca em Alcântara ou Belém", 6, "alimentação",
    notes="Orçamento estimado €12–16 para 2 pessoas.", duration=60)

# ── DIA 2 — 9 Abr — Lisboa ──────────────────────────────────────────────────
p = plan("lisboa", "2026-04-09", 2,
    notes="Manhã em Belém, tarde em Alfama. Usar Lisboa Card ao máximo.")
visit(p["id"], "🏛️ Mosteiro dos Jerónimos (manhã cedo, evitar filas)", 1, "espiritual",
    notes="Chegar às 09:30. Lisboa Card GRÁTIS. Túmulo de Vasco da Gama e Luís de Camões.",
    ticket=True, price=0.0, opening="09:30", closing="17:30", duration=90)
visit(p["id"], "🥐 Pastéis de Belém — padaria original desde 1837", 2, "alimentação",
    notes="~€1,50 cada. Fila vale a pena.", duration=30)
visit(p["id"], "🏛️ Elevador de Santa Justa — Lisboa Card GRÁTIS (normal €5/pp)", 3, "cultural",
    notes="Ir antes das 14:00 ou após as 17:00 para evitar filas.",
    ticket=True, price=0.0, opening="07:30", closing="21:00", duration=30)
visit(p["id"], "🏛️ Arco da Rua Augusta — Lisboa Card GRÁTIS", 4, "cultural",
    ticket=True, price=0.0, duration=30)
visit(p["id"], "Praça do Comércio e beira-rio", 5, "cultural", ticket=False, duration=30)
visit(p["id"], "Chiado + Bairro Alto (caminhada)", 6, "cultural",
    notes="Livraria Bertrand — entrada gratuita (mais antiga do mundo em funcionamento).", duration=60)
visit(p["id"], "🚃 Bonde 28 → Alfama (Lisboa Card GRÁTIS)", 7, "transporte",
    notes="Embarcar em Martim Moniz.", duration=30)
visit(p["id"], "🏰 Castelo de São Jorge — Lisboa Card GRÁTIS (normal €15/pp)", 8, "cultural",
    notes="Fechar às 18:00 em abril.",
    ticket=True, price=0.0, opening="09:00", closing="18:00", duration=60)
visit(p["id"], "🙏 Sé Catedral de Lisboa — catedral do século XII", 9, "espiritual",
    ticket=False, duration=30)
visit(p["id"], "🙏 Igreja de Santo António — local de nascimento de Santo Antônio de Pádua", 10, "espiritual",
    ticket=False, duration=20)
visit(p["id"], "Miradouro da Graça — melhor vista panorâmica de Lisboa", 11, "cultural",
    ticket=False, duration=30)
visit(p["id"], "Jantar: tasca em Alfama (~€12–16)", 12, "alimentação", duration=60)

# ── DIA 3 — 10 Abr — Lisboa ─────────────────────────────────────────────────
p = plan("lisboa", "2026-04-10", 3,
    notes="Lisboa Card válido até ~15:00. Aproveitar ao máximo pela manhã. Feira da Ladra FECHADA (só ter e sáb).")
visit(p["id"], "🏛️ Panteão Nacional — Lisboa Card GRÁTIS (normal €4/pp)", 1, "cultural",
    notes="Túmulo de Amália Rodrigues. Vista do Tejo do terraço. Aberto ter–dom 10:00–17:00.",
    ticket=True, price=0.0, opening="10:00", closing="17:00", duration=60)
visit(p["id"], "🙏 Igreja de São Vicente de Fora — panteão real", 2, "espiritual",
    ticket=False, duration=30)
visit(p["id"], "🏛️ Museu do Fado — Lisboa Card GRÁTIS (normal €5/pp)", 3, "cultural",
    ticket=True, price=0.0, opening="10:00", closing="18:00", duration=60)
visit(p["id"], "🏛️ Museu Nacional dos Coches — Lisboa Card GRÁTIS (normal €10/pp)", 4, "cultural",
    notes="70+ carruagens reais de 3 séculos. Aberto ter–dom 10:00–18:00.",
    ticket=True, price=0.0, opening="10:00", closing="18:00", duration=75)
visit(p["id"], "🏛️ Palácio Nacional da Ajuda — Lisboa Card GRÁTIS", 5, "cultural",
    ticket=True, price=0.0, duration=45)
visit(p["id"], "🙏 Igreja de São Roque — interior jesuíta mais rico do mundo", 6, "espiritual",
    notes="Revestida de lápis-lazúli, ouro e mármore. Entrada gratuita.",
    ticket=False, opening="09:00", closing="17:00", duration=45)
visit(p["id"], "Compras de lembrança: latas de sardinha, azulejos, cerâmica (~€20–30)", 7, "compras",
    notes="Usar descontos do Lisboa Card (5–10%) em lojas participantes antes das 15:00.", duration=60)
visit(p["id"], "Jantar de despedida com vista para o Tejo (~€16–22)", 8, "alimentação", duration=75)

# ── DIA 4 — 11 Abr — Lisboa (dia de viagem) ─────────────────────────────────
p = plan("lisboa", "2026-04-11", 4,
    notes="Saída do hotel às 11:00. Tarde livre. Voo às 20:35 — partir para aeroporto às 18:30.",
    transport_note="Metrô Linha Vermelha → Aeroporto (30 min, €1,65). ✈️ FR9904 LIS→FCO 20:35",
    is_travel=True)
visit(p["id"], "Miradouro de Santa Catarina — favorito dos locais", 1, "cultural",
    ticket=False, duration=30)
visit(p["id"], "🙏 Igreja de Santa Luzia — oração de despedida de Lisboa", 2, "espiritual",
    ticket=False, duration=20)
visit(p["id"], "Almoço leve: bifanas ou tosta mista (~€4–6)", 3, "alimentação", duration=30)
visit(p["id"], "✈️ Voo Ryanair FR9904: Lisboa LIS → Roma FCO (20:35 → 00:35+1)", 4, "transporte",
    notes="Partir para aeroporto às 18:30. Chegada Roma meia-noite — ônibus Terravision FCO→Termini €6.",
    ticket=True, price=259.57, duration=120)

# ── DIA 5 — 12 Abr — Roma (chegada + Vaticano) ──────────────────────────────
p = plan("roma", "2026-04-12", 5,
    notes="Chegada à meia-noite. Descansar até 09:00. Check-in a partir de 13:00.",
    transport_note="Ônibus Terravision FCO→Termini €6. Ligar hotel antes: +39 393 606 4301")
visit(p["id"], "Descanso após chegada noturna", 1, "descanso",
    notes="Voo chega 00:35. Dormir até 09:00.", duration=480)
visit(p["id"], "🙏 Basílica de São Pedro — Pietà de Michelangelo, Baldaquino de Bernini", 2, "espiritual",
    notes="Entrada gratuita. Uma das maravilhas do mundo.",
    ticket=False, opening="07:00", closing="19:00", duration=90)
visit(p["id"], "🔭 Cúpula de São Pedro — vista panorâmica de Roma", 3, "cultural",
    notes="€8 pelas escadas / €10 de elevador. Vale muito!",
    ticket=True, price=8.0, opening="08:00", closing="18:00", duration=60)
visit(p["id"], "🙏 Grutas Vaticanas — túmulos papais sob a Basílica", 4, "espiritual",
    ticket=False, duration=30)
visit(p["id"], "Castel Sant'Angelo — vista externa (passeio gratuito)", 5, "cultural",
    ticket=False, duration=30)

# ── DIA 6 — 13 Abr — Roma Antiga ────────────────────────────────────────────
p = plan("roma", "2026-04-13", 6,
    notes="Roma Antiga: Coliseu, Foro Romano, grandes basílicas.")
visit(p["id"], "🙏 Basílica de São Clemente — 3 camadas históricas séc. IV–XII", 1, "espiritual",
    notes="~€10/pp. Uma das experiências arqueológicas mais únicas de Roma.",
    ticket=True, price=10.0, opening="09:00", closing="18:00", duration=60)
visit(p["id"], "🏛️ Coliseu — reservar online em coopculture.it!", 2, "cultural",
    notes="€16/pp. RESERVAR ONLINE para pular 3h de fila.",
    ticket=True, price=16.0, opening="09:00", closing="19:00", duration=90)
visit(p["id"], "🏛️ Foro Romano + Monte Palatino (incluído no Coliseu)", 3, "cultural",
    ticket=False, duration=60)
visit(p["id"], "Arco de Constantino (exterior gratuito)", 4, "cultural", ticket=False, duration=20)
visit(p["id"], "🙏 Basílica de São João de Latrão — catedral do próprio Papa", 5, "espiritual",
    ticket=False, opening="07:00", closing="18:30", duration=45)
visit(p["id"], "🙏 Basílica de Santa Cruz de Jerusalém — relíquias da Vera Cruz", 6, "espiritual",
    ticket=False, duration=30)
visit(p["id"], "🙏 Basílica de Santa Maria Maior — Basílica Papal", 7, "espiritual",
    ticket=False, opening="07:00", closing="19:00", duration=30)
visit(p["id"], "Jantar no bairro Testaccio (~€12)", 8, "alimentação", duration=60)

# ── DIA 7 — 14 Abr — Trastevere + Roma Barroca ──────────────────────────────
p = plan("roma", "2026-04-14", 7,
    notes="Fontana di Trevi cedo para evitar multidão. Trastevere à tarde/noite.")
visit(p["id"], "🏛️ Fontana di Trevi — ir às 07:00 para evitar multidão", 1, "cultural",
    notes="Gratuito. Ir bem cedo!", ticket=False, opening="00:00", closing="23:59", duration=30)
visit(p["id"], "Piazza di Spagna + Escadaria Espanhola", 2, "cultural", ticket=False, duration=30)
visit(p["id"], "Villa Borghese — parque (passeio gratuito)", 3, "cultural", ticket=False, duration=45)
visit(p["id"], "🙏 Basílica de Sant'Agostino — ícone da Madonna venerado", 4, "espiritual",
    ticket=False, duration=30)
visit(p["id"], "Piazza Navona — fontes de Bernini", 5, "cultural", ticket=False, duration=30)
visit(p["id"], "🙏 Basílica de Santa Maria in Trastevere — mosaicos dourados do séc. IV", 6, "espiritual",
    ticket=False, opening="07:30", closing="21:00", duration=45)
visit(p["id"], "Caminhada noturna em Trastevere — bairro mais bonito de Roma", 7, "cultural",
    ticket=False, duration=60)
visit(p["id"], "Jantar em Trastevere (~€12–16)", 8, "alimentação", duration=60)

# ── DIA 8 — 15 Abr — Museus do Vaticano ─────────────────────────────────────
p = plan("roma", "2026-04-15", 8,
    notes="Museus do Vaticano — chegar às 08:00. Reservar em museivaticani.va ANTES DA VIAGEM.")
visit(p["id"], "🎨 Museus do Vaticano + Capela Sistina (chegar às 08:00)", 1, "cultural",
    notes="€17/pp. RESERVAR em museivaticani.va — pula 3h de fila. Teto de Michelangelo, Salas de Rafael, Laocoonte, Galeria dos Mapas.",
    ticket=True, price=17.0, opening="09:00", closing="18:00", duration=240)
visit(p["id"], "🙏 Basílica de São Pedro — segunda visita, oração tranquila", 2, "espiritual",
    ticket=False, duration=60)
visit(p["id"], "🙏 Caminhada meditativa pela Via della Conciliazione (noite)", 3, "espiritual",
    ticket=False, duration=30)

# ── DIA 9 — 16 Abr — Roma espiritualidade + preparação ─────────────────────
p = plan("roma", "2026-04-16", 9,
    notes="Dia de espiritualidade e descanso. Fazer as malas à noite.")
visit(p["id"], "Piazza Repubblica e Terme di Diocleziano (exterior gratuito)", 1, "cultural",
    ticket=False, duration=30)
visit(p["id"], "🙏 Basílica de Santa Maria degli Angeli — construída por Michelangelo dentro de termas romanas", 2, "espiritual",
    ticket=False, opening="07:00", closing="19:30", duration=45)
visit(p["id"], "🙏 Visita a igrejas históricas próximas à Termini (gratuitas)", 3, "espiritual",
    notes="Roma tem uma igreja a cada 200m. Explorar livremente.", ticket=False, duration=90)
visit(p["id"], "Caminhada às margens do Tibre", 4, "cultural", ticket=False, duration=60)
visit(p["id"], "Fazer as malas — partida amanhã cedo para Assis", 5, "logística", duration=60)

# ── DIA 10 — 17 Abr — Roma → Assis (dia de viagem) ─────────────────────────
p = plan("assis", "2026-04-17", 10,
    notes="Check-out às 11:00. Trem para Assis ~09:30. Chegada e primeira caminhada medieval.",
    transport_note="Trem Roma Termini → Assis (~09:30, mudança em Foligno, ~3h, €18–22). Comprar em trenitalia.it",
    is_travel=True)
visit(p["id"], "🚆 Trem Roma Termini → Assis (mudança em Foligno, ~3h)", 1, "transporte",
    notes="Comprar com antecedência em trenitalia.it. ~€18–22/pp.",
    ticket=True, price=20.0, duration=180)
visit(p["id"], "Check-in Sogni d'Assisi + descanso", 2, "logística", duration=60)
visit(p["id"], "🙏 Primeira caminhada pelas ruas medievais de Assis", 3, "espiritual",
    notes="Momento de transição espiritual: entrar na cidade de São Francisco.", ticket=False, duration=90)

# ── DIA 11 — 18 Abr — Assis (coração espiritual da viagem) ─────────────────
p = plan("assis", "2026-04-18", 11,
    notes="O dia mais sagrado da peregrinação. Laudes às 07:30 com os frades franciscanos.")
visit(p["id"], "🙏 Basílica de São Francisco — Laudes com os frades (07:30)", 1, "espiritual",
    notes="CHEGADA ÀS 07:30 para as Laudes. Basílica Superior: afrescos de Giotto. Basílica Inferior: cripta com o túmulo de São Francisco. ENTRADA GRATUITA.",
    ticket=False, opening="06:00", closing="19:00", duration=120)
visit(p["id"], "🙏 Porziuncola — Santa Maria degli Angeli (ônibus 15 min ou 4km a pé)", 2, "espiritual",
    notes="A minúscula capelinha onde nasceu a Ordem Franciscana. Gratuito.",
    ticket=False, duration=60)
visit(p["id"], "Almoço: restaurante simples ou refeitório franciscano (~€10)", 3, "alimentação", duration=60)
visit(p["id"], "🙏 Eremo di San Damiano — 'Francisco, vai restaurar minha Igreja' (1km abaixo das muralhas)", 4, "espiritual",
    notes="Gratuito. 1km descendo das muralhas medievais.", ticket=False, duration=45)
visit(p["id"], "🙏 Basílica de Santa Clara — túmulo de Santa Clara de Assis", 5, "espiritual",
    ticket=False, opening="06:30", closing="19:00", duration=45)
visit(p["id"], "Piazza del Comune — centro medieval", 6, "cultural", ticket=False, duration=30)
visit(p["id"], "🙏 Oração da tarde na Basílica de São Francisco", 7, "espiritual",
    ticket=False, duration=45)

# ── DIA 12 — 19 Abr — Assis → Florença (dia de viagem) ─────────────────────
p = plan("florenca", "2026-04-19", 12,
    notes="Missa às 10:00, saída ~10:30. Trem para Florença.",
    transport_note="Trem Assis → Florença SMN (~10:00, mudança em Terontola, ~3h, €15–22). Bonde T2 SMN → Novoli.",
    is_travel=True)
visit(p["id"], "🙏 Missa na Basílica de São Francisco (~10:00)", 1, "espiritual",
    notes="Missa dominical. Último contato espiritual com Assis.", ticket=False, duration=60)
visit(p["id"], "🏰 Rocca Maggiore — fortaleza medieval, vista panorâmica do Vale de Espoleto", 2, "cultural",
    notes="Gratuito / €3,50. Vista magnífica.", ticket=True, price=3.50, duration=45)
visit(p["id"], "🚆 Trem Assis → Florença (mudança em Terontola, ~3h)", 3, "transporte",
    ticket=True, price=18.0, duration=180)
visit(p["id"], "🚋 Bonde T2: Estação SMN → Novoli (parada do hotel AUTO PARK)", 4, "transporte",
    notes="OBRIGATÓRIO — hotel não é acessível a pé da estação (4km). €1,70.",
    ticket=True, price=1.70, duration=30)

# ── DIA 13 — 20 Abr — Florença Sagrada ──────────────────────────────────────
p = plan("florenca", "2026-04-20", 13,
    notes="Bonde T2 ao centro. Não perder Vespers no San Miniato às 17:30 — um dos momentos mais bonitos da viagem.")
visit(p["id"], "🚋 Bonde T2 → centro (~25 min, €1,70)", 1, "transporte", ticket=True, price=1.70, duration=25)
visit(p["id"], "🙏 Catedral de Santa Maria del Fiore (Duomo) — interior gratuito", 2, "espiritual",
    notes="Cúpula de Brunelleschi: €20/pp opcional.", ticket=False, opening="10:00", closing="16:30", duration=60)
visit(p["id"], "🙏 Batistério de San Giovanni — Portas do Paraíso de Ghiberti", 3, "espiritual",
    notes="Exterior gratuito / interior €5.", ticket=True, price=5.0, duration=30)
visit(p["id"], "🙏 Basílica de Santa Croce — túmulos de Michelangelo, Galileu, Dante (~€8/pp)", 4, "espiritual",
    ticket=True, price=8.0, opening="09:30", closing="17:00", duration=60)
visit(p["id"], "Piazza della Signoria (gratuito)", 5, "cultural", ticket=False, duration=30)
visit(p["id"], "Ponte Vecchio — ponte dos joalheiros do séc. XIV", 6, "cultural", ticket=False, duration=30)
visit(p["id"], "Almoço: Mercado Central ou delicatessen (~€8–12)", 7, "alimentação", duration=45)
visit(p["id"], "Bairro Oltrarno — quarteirão dos artesãos (passeio gratuito)", 8, "cultural", ticket=False, duration=45)
visit(p["id"], "🙏 Basílica di San Miniato al Monte — monges beneditinos cantam Vésperas às 17:30", 9, "espiritual",
    notes="⭐ NÃO PERDER. Um dos momentos mais emocionantes em Florença. Gratuito.",
    ticket=False, opening="09:30", closing="19:00", duration=90)
visit(p["id"], "Piazzale Michelangelo — pôr do sol sobre Florença", 10, "cultural", ticket=False, duration=45)
visit(p["id"], "Jantar em Oltrarno (~€12–15)", 11, "alimentação", duration=60)

# ── DIA 14 — 21 Abr — Florença → Pádua (dia de viagem) ─────────────────────
p = plan("padua", "2026-04-21", 14,
    notes="Manhã em Florença, tarde em Pádua.",
    transport_note="Frecciarossa Florença SMN → Pádua (~12:00, 1h direto, €20–40). Comprar 15+ dias antes = €20.",
    is_travel=True)
visit(p["id"], "🙏 Basílica di Santa Maria Novella — afrescos do séc. XIV (~€7,50/pp)", 1, "espiritual",
    ticket=True, price=7.50, opening="09:00", closing="17:00", duration=60)
visit(p["id"], "🙏 Oratório dos Buonomini di San Martino — pequena capelinha medieval de caridade", 2, "espiritual",
    ticket=False, duration=20)
visit(p["id"], "🚆 Frecciarossa Florença SMN → Pádua (~12:00, 1h direto)", 3, "transporte",
    notes="Comprar com antecedência = €20. O trecho mais rápido e confortável da viagem.",
    ticket=True, price=20.0, duration=60)
visit(p["id"], "Check-in Hotel Sagittario (14:30) + caminhada até a Basílica de Santo Antônio", 4, "logística",
    duration=60)

# ── DIA 15 — 22 Abr — Santo Antônio + dia em Veneza ─────────────────────────
p = plan("padua", "2026-04-22", 15,
    notes="Manhã: Basílica de Santo Antônio (chegar às 07:30). Tarde: excursão a Veneza (trem 30 min).")
visit(p["id"], "🙏 Basílica de Santo Antônio de Pádua — Missa das 08:00 (chegar 07:30)", 1, "espiritual",
    notes="⭐ Tocar o túmulo de Santo Antônio — momento espiritual central da peregrinação. Capelinha das Relíquias: língua e maxilar incorruptos. Gratuito.",
    ticket=False, opening="06:20", closing="19:45", duration=120)
visit(p["id"], "🙏 Oratório de San Giorgio — afrescos de Altichiero (~€3/pp)", 2, "espiritual",
    ticket=True, price=3.0, duration=30)
visit(p["id"], "Prato della Valle — segunda maior praça da Europa, 78 estátuas", 3, "cultural",
    ticket=False, duration=30)
visit(p["id"], "🚆 Trem Pádua → Veneza Santa Lúcia (30 min, ~€4–6)", 4, "transporte",
    ticket=True, price=5.0, duration=30)
visit(p["id"], "🙏 Basílica de São Marcos — mosaicos dourados bizantinos (interior gratuito / Pala d'Oro €5)", 5, "espiritual",
    ticket=False, opening="09:45", closing="17:00", duration=90)
visit(p["id"], "Ponte de Rialto e Canal Grande", 6, "cultural", ticket=False, duration=45)
visit(p["id"], "🙏 Santa Maria Gloriosa dei Frari — Assunção de Ticiano (~€5/pp)", 7, "espiritual",
    ticket=True, price=5.0, duration=45)
visit(p["id"], "Caminhar pelas sestieri de Veneza — a melhor atividade de Veneza", 8, "cultural",
    ticket=False, duration=90)
visit(p["id"], "🚆 Retorno a Pádua (~20:00)", 9, "transporte", ticket=True, price=5.0, duration=30)

# ── DIA 16 — 23 Abr — Pádua → Mestre ────────────────────────────────────────
p = plan("mestre", "2026-04-23", 16,
    notes="Manhã: Cappella degli Scrovegni (RESERVA OBRIGATÓRIA). Tarde: check-in Mestre + Veneza.",
    transport_note="Trem Pádua → Mestre (30 min, €3–5). Trem Mestre → Veneza (10 min, €1,50).",
    is_travel=True)
visit(p["id"], "🙏 Cappella degli Scrovegni — afrescos mais importantes de Giotto (€15/pp)", 1, "espiritual",
    notes="⚠️ RESERVA OBRIGATÓRIA em bookingpadova.it. Afrescos do séc. XIV.",
    ticket=True, price=15.0, opening="09:00", closing="19:00", duration=60)
visit(p["id"], "🙏 Catedral de Pádua + Batistério — afrescos de Giusto de Menabuoi (~€3/pp)", 2, "espiritual",
    ticket=True, price=3.0, duration=45)
visit(p["id"], "🚆 Trem Pádua → Mestre (30 min)", 3, "transporte",
    ticket=True, price=4.0, duration=30)
visit(p["id"], "Check-in a&o Hostel Mestre (15:00) + guardar malas", 4, "logística", duration=30)
visit(p["id"], "🚆 Trem Mestre → Veneza (10 min, €1,50)", 5, "transporte", ticket=True, price=1.50, duration=10)
visit(p["id"], "Ilha de Murano — fábrica de vidro (entrada gratuita)", 6, "cultural",
    ticket=False, duration=90)
visit(p["id"], "Dorsoduro — bairro mais tranquilo de Veneza", 7, "cultural", ticket=False, duration=60)
visit(p["id"], "🙏 Igreja della Salute — basílica barroca na entrada do Canal Grande", 8, "espiritual",
    ticket=False, duration=30)

# ── DIA 17 — 24 Abr — Veneza dia completo ────────────────────────────────────
p = plan("mestre", "2026-04-24", 17,
    notes="Dia completo em Veneza. ⚠️ Auto-cobrança Bernina $327,78 USD no Visa 6601 HOJE.")
visit(p["id"], "🚆 Trem Mestre → Veneza Santa Lúcia (10 min, €1,50)", 1, "transporte",
    ticket=True, price=1.50, duration=10)
visit(p["id"], "🙏 Basílica de São Marcos — chegar às 09:00 (gratuito / Pala d'Oro €5)", 2, "espiritual",
    ticket=False, opening="09:45", closing="17:00", duration=90)
visit(p["id"], "Ponte dos Suspiros — vista da Ponte della Paglia", 3, "cultural", ticket=False, duration=20)
visit(p["id"], "Canal Grande de vaporetto Linha 1 (passe diário €9,50)", 4, "cultural",
    ticket=True, price=9.50, duration=60)
visit(p["id"], "Almoço: cicchetti em um bar bacaro (~€6–8)", 5, "alimentação", duration=45)
visit(p["id"], "Gueto Judaico — primeiro gueto judeu do mundo", 6, "cultural", ticket=False, duration=30)
visit(p["id"], "Se perder em Veneza — a melhor atividade possível", 7, "cultural", ticket=False, duration=120)
visit(p["id"], "🙏 Chiesa dei Gesuati — teto de Tiepolo (~€3/pp)", 8, "espiritual",
    ticket=True, price=3.0, duration=30)
visit(p["id"], "Punta della Dogana — pôr do sol no Canal Grande", 9, "cultural", ticket=False, duration=45)
visit(p["id"], "Jantar em Cannaregio — bairro mais autêntico e barato (~€14–18)", 10, "alimentação", duration=75)

# ── DIA 18 — 25 Abr — Mestre → Bérgamo ──────────────────────────────────────
p = plan("bergamo", "2026-04-25", 18,
    notes="Nota: 25 Abr = Dia da Libertação italiana (feriado nacional). Algumas lojas fechadas.",
    transport_note="Trem Mestre → Bérgamo via Milão (~2,5h, €20–30). Funicolare → Città Alta (€1,30).",
    is_travel=True)
visit(p["id"], "🚆 Trem Mestre → Veneza (manhã)", 1, "transporte", ticket=True, price=1.50, duration=10)
visit(p["id"], "🙏 Madonna dell'Orto — igreja de Tintoretto em Cannaregio (gratuito / €3)", 2, "espiritual",
    ticket=False, duration=45)
visit(p["id"], "Check-out hostel Mestre (~12:00)", 3, "logística", duration=30)
visit(p["id"], "🚆 Trem Mestre → Bérgamo via Milão (~2,5h, €20–30)", 4, "transporte",
    ticket=True, price=25.0, duration=150)
visit(p["id"], "Check-in Stop & Sleep Bérgamo (✅ já pago em BRL)", 5, "logística", duration=30)
visit(p["id"], "🚡 Funicolare → Città Alta (€1,30)", 6, "transporte", ticket=True, price=1.30, duration=10)
visit(p["id"], "🙏 Basílica di Santa Maria Maggiore — interior barroco esplêndido", 7, "espiritual",
    ticket=False, opening="09:00", closing="12:30", duration=45)
visit(p["id"], "Piazza Vecchia — praça mais bonita da Lombardia", 8, "cultural", ticket=False, duration=30)
visit(p["id"], "Jantar em Città Alta (~€12–16)", 9, "alimentação", duration=60)

# ── DIA 19 — 26 Abr — Bérgamo medieval ──────────────────────────────────────
p = plan("bergamo", "2026-04-26", 19,
    notes="Domingo em Bérgamo. À noite: preparar mochila pequena para amanhã (roupas quentes para os Alpes!)")
visit(p["id"], "🙏 Missa dominical — Cattedrale di Sant'Alessandro ou Santa Maria Maggiore (~10:00)", 1, "espiritual",
    ticket=False, duration=75)
visit(p["id"], "Città Alta — muralhas venezianas (Patrimônio UNESCO)", 2, "cultural", ticket=False, duration=90)
visit(p["id"], "🙏 Cappella Colleoni — obra-prima renascentista", 3, "espiritual",
    ticket=False, duration=30)
visit(p["id"], "Torre del Campanone — panorama dos Alpes (~€5/pp)", 4, "cultural",
    ticket=True, price=5.0, duration=30)
visit(p["id"], "Almoço: polenta e casoncelli bergamaschi — especialidade local (~€10–12)", 5, "alimentação", duration=60)
visit(p["id"], "🙏 Convento di Astino — convento medieval e jardins (~3km, gratuito)", 6, "espiritual",
    ticket=False, duration=60)
visit(p["id"], "⚠️ Preparar mochila leve com roupas quentes para excursão Bernina amanhã", 7, "logística",
    notes="LEVAR: passaportes, roupas quentes, lanche, câmera.", duration=30)

# ── DIA 20 — 27 Abr — Trem Bernina / Alpes Suíços ──────────────────────────
p = plan("bergamo", "2026-04-27", 20,
    notes="⭐ DIA MAIS LOGISTICAMENTE CRÍTICO DA VIAGEM. ⏰ ALARME 05:00 — INEGOCIÁVEL.",
    transport_note="🚆 Trem Bérgamo→Milão ~05:40. Ponto de encontro: parada ônibus Hotel Excelsior Gallia, Milão — chegar às 07:15.")
visit(p["id"], "⏰ ALARME 05:00 — levantar e sair rumo à estação", 1, "logística",
    notes="⚠️ ALARME CRÍTICO. Não pode perder este trem!",
    opening="05:00", duration=30)
visit(p["id"], "🚆 Trem Bérgamo → Milão Centrale (~05:40, 50 min, €5–7)", 2, "transporte",
    notes="Verificar horário exato em trenitalia.it ANTES da viagem.",
    ticket=True, price=6.0, duration=50)
visit(p["id"], "🏔️ Excursão Trem Bernina — Alpes Suíços (12h, já pago $327,78 USD)", 3, "cultural",
    notes="⭐ Trem mais panorâmico do mundo (Patrimônio UNESCO). Túneis em espiral, viadutos históricos, geleiras, lagos alpinos. São Moritz → Tirano via Linha Bernina (4h de paisagem). LEVAR PASSAPORTES. Roupas quentes obrigatórias.",
    ticket=True, price=303.0, opening="07:15", closing="19:30", duration=720)
visit(p["id"], "🚆 Trem Milão → Bérgamo (~20:30, 50 min, €5–7)", 4, "transporte",
    ticket=True, price=6.0, duration=50)
visit(p["id"], "Jantar leve + descanso", 5, "alimentação", duration=45)

# ── DIA 21 — 28 Abr — Bérgamo → Paris (dia de viagem) ───────────────────────
p = plan("paris", "2026-04-28", 21,
    notes="Despedida da Itália. Voo às 16:25.",
    transport_note="Ônibus ATB linha 1 → Aeroporto Orio al Serio BGY (~20 min, €2–3, partir ~14:00). ✈️ FR3501 → Beauvais. Ônibus → Paris Porte Maillot. Metrô Linha 13.",
    is_travel=True)
visit(p["id"], "☕ Café da manhã tranquilo em Bérgamo", 1, "alimentação", duration=45)
visit(p["id"], "🙏 Chiesa di Sant'Alessandro in Colonna — oração de despedida da Itália", 2, "espiritual",
    ticket=False, duration=30)
visit(p["id"], "🚌 Ônibus ATB linha 1 → Aeroporto Orio al Serio BGY (~20 min, ~€2)", 3, "transporte",
    notes="Partir ~14:00.", ticket=True, price=2.0, duration=20)
visit(p["id"], "✈️ Ryanair FR3501: Bérgamo BGY → Paris Beauvais BVA (16:25 → 18:00)", 4, "transporte",
    ticket=True, price=115.52, duration=95)
visit(p["id"], "🚌 Ônibus Beauvais → Paris Porte Maillot (~1h15, €17–20 — beauvaisbus.com)", 5, "transporte",
    ticket=True, price=18.0, duration=75)
visit(p["id"], "🚇 Metrô Linha 13 → Saint-Ouen + check-in HotelF1", 6, "transporte",
    ticket=True, price=2.0, duration=30)

# ── DIA 22 — 29 Abr — Paris: Notre Dame + Île de la Cité ────────────────────
p = plan("paris", "2026-04-29", 22,
    notes="Notre Dame RESTAURADA após reabertura em dezembro de 2024 — experiência extraordinária.")
visit(p["id"], "🚇 Metrô Linha 13 → Cité", 1, "transporte", ticket=True, price=2.0, duration=25)
visit(p["id"], "🙏 Catedral Notre Dame de Paris — RESTAURADA (Missa 08:30, gratuito)", 2, "espiritual",
    notes="⭐ RESTAURADA após reabertura dez 2024 — mais bela que antes do incêndio de 2019. Entrar em uma catedral renascida é extraordinário.",
    ticket=False, opening="08:00", closing="18:45", duration=90)
visit(p["id"], "Île de la Cité — passeio pela ilha histórica", 3, "cultural", ticket=False, duration=30)
visit(p["id"], "🙏 Sainte-Chapelle — vitrais góticos mais belos do mundo (€13/pp)", 4, "espiritual",
    ticket=True, price=13.0, opening="09:00", closing="17:00", duration=60)
visit(p["id"], "Pont Neuf — ponte mais antiga de Paris", 5, "cultural", ticket=False, duration=20)
visit(p["id"], "Quartier Latin — passeio gratuito", 6, "cultural", ticket=False, duration=45)
visit(p["id"], "🙏 Igreja Saint-Sulpice — segunda maior de Paris, órgão histórico", 7, "espiritual",
    ticket=False, opening="07:30", closing="19:30", duration=30)
visit(p["id"], "Jardim de Luxemburgo (gratuito)", 8, "cultural", ticket=False, duration=45)
visit(p["id"], "Jantar: crêperie no Quartier Latin (~€12–15)", 9, "alimentação", duration=60)

# ── DIA 23 — 30 Abr — Paris: Torre Eiffel + Montmartre ─────────────────────
p = plan("paris", "2026-04-30", 23,
    notes="Torre Eiffel pela manhã (reservar online!). Montmartre e Sacré-Cœur à tarde.")
visit(p["id"], "🗼 Torre Eiffel — reservar online! (€29/pp ao topo / €11 1º andar)", 1, "cultural",
    notes="Ou admirar do Champ de Mars — igualmente bonito e gratuito.",
    ticket=True, price=11.0, opening="09:00", closing="23:45", duration=120)
visit(p["id"], "Piquenique no Champ de Mars (supermercado ~€8 para 2)", 2, "alimentação", duration=60)
visit(p["id"], "Museu do Louvre OU Musée d'Orsay — escolher um (~€15–22/pp)", 3, "cultural",
    notes="Escolher apenas um para não ficar exausto.",
    ticket=True, price=17.0, opening="09:00", closing="18:00", duration=180)
visit(p["id"], "Montmartre — bairro dos artistas", 4, "cultural", ticket=False, duration=60)
visit(p["id"], "🙏 Basílica do Sacré-Cœur — panorama de Paris, oração (gratuito)", 5, "espiritual",
    notes="Uma das experiências mais espirituais da viagem. Vista de 360° sobre Paris.",
    ticket=False, opening="06:00", closing="22:30", duration=60)
visit(p["id"], "Place du Tertre — praça dos artistas", 6, "cultural", ticket=False, duration=30)
visit(p["id"], "Pôr do sol sobre Paris desde Montmartre", 7, "cultural", ticket=False, duration=45)
visit(p["id"], "Jantar: bistrô em Montmartre (~€14–18)", 8, "alimentação", duration=75)

# ── DIA 24 — 1 Mai — Paris → Lisboa (dia de viagem) ─────────────────────────
p = plan("lisboa2", "2026-05-01", 24,
    notes="1 Mai = Feriado do Trabalho na França — algumas lojas e museus fechados. Check-out às 10:00.",
    transport_note="🚌 Ônibus → Beauvais BVA (Porte Maillot ~13:30). ✈️ FR1084 → Lisboa 15:55. Metrô Linha Verde no aeroporto.",
    is_travel=True)
visit(p["id"], "Marché aux Puces de Saint-Ouen — mercado de pulgas (ao lado do hotel, gratuito)", 1, "cultural",
    notes="Maior mercado de antiguidades do mundo. Explorar pela manhã.", ticket=False, duration=90)
visit(p["id"], "🙏 Oração final em Paris em igreja local", 2, "espiritual", ticket=False, duration=20)
visit(p["id"], "🚌 Ônibus → Aeroporto Beauvais BVA (partir ~13:30 de Porte Maillot)", 3, "transporte",
    ticket=True, price=18.0, duration=75)
visit(p["id"], "✈️ Ryanair FR1084: Paris Beauvais BVA → Lisboa LIS (15:55 → 17:30)", 4, "transporte",
    ticket=True, price=265.83, duration=95)
visit(p["id"], "🚇 Metrô Linha Verde → nova acomodação em Lisboa (€1,65)", 5, "transporte",
    ticket=True, price=1.65, duration=30)

# ── DIA 25 — 2 Mai — Lisboa retorno (descanso) ──────────────────────────────
p = plan("lisboa2", "2026-05-02", 25,
    notes="Ritmo lento — recuperação após 24 dias intensos.")
visit(p["id"], "Café da manhã lento — pastelaria do bairro (~€3)", 1, "alimentação", duration=45)
visit(p["id"], "🙏 Igreja de São Roque — interior jesuíta mais rico do mundo", 2, "espiritual",
    ticket=False, duration=45)
visit(p["id"], "Chiado + Bairro Alto — passeio tranquilo", 3, "cultural", ticket=False, duration=90)
visit(p["id"], "Livraria Bertrand (entrada gratuita)", 4, "cultural", ticket=False, duration=30)
visit(p["id"], "Almoço: tasca do bairro (~€10–12)", 5, "alimentação", duration=60)
visit(p["id"], "Descanso da tarde — o corpo precisa", 6, "descanso", duration=120)
visit(p["id"], "🙏 Oração da tarde", 7, "espiritual", ticket=False, duration=30)

# ── DIA 26 — 3 Mai — FÁTIMA (culminação sagrada da viagem) ───────────────────
p = plan("fatima", "2026-05-03", 26,
    notes="⭐ O DESTINO ESPIRITUAL MAIS IMPORTANTE DA VIAGEM.",
    transport_note="Ônibus Rede Expressos: Terminal Sete Rios → Fátima. Partir 07:30, chegar ~09:10 (~€12–15/pp ida).",
    is_travel=True)
visit(p["id"], "🚌 Ônibus Rede Expressos: Lisboa Sete Rios → Fátima (07:30, ~1h40)", 1, "transporte",
    ticket=True, price=26.0, duration=100)
visit(p["id"], "🙏 Capelinha das Aparições — local exato das aparições de 1917", 2, "espiritual",
    notes="⭐ Acender velas juntos, rezar como casal — momento espiritual mais íntimo de toda a viagem. Missa às 10:00.",
    ticket=False, opening="06:00", closing="22:00", duration=90)
visit(p["id"], "🙏 Basílica de Nossa Senhora do Rosário — túmulos de Jacinta, Francisco e Lúcia", 3, "espiritual",
    ticket=False, duration=60)
visit(p["id"], "🙏 Basílica da Santíssima Trindade — maior basílica de Portugal", 4, "espiritual",
    ticket=False, duration=45)
visit(p["id"], "Via Sacra — 14 estações, caminhada de oração", 5, "espiritual",
    ticket=False, duration=60)
visit(p["id"], "Almoço próximo ao santuário (~€10–12)", 6, "alimentação", duration=60)
visit(p["id"], "Museu de Fátima — história das aparições (~€3/pp)", 7, "cultural",
    ticket=True, price=3.0, duration=45)
visit(p["id"], "🚌 Ônibus retorno: Fátima → Lisboa (~17:00, ~18:40 chegada)", 8, "transporte",
    ticket=True, price=26.0, duration=100)

# ── DIA 27 — 4 Mai — Lisboa despedida ────────────────────────────────────────
p = plan("fatima", "2026-05-04", 27,
    notes="Fechar o círculo: a jornada começou em Belém no Dia 2 e termina em Belém hoje.")
visit(p["id"], "🙏 Mosteiro dos Jerónimos — Missa das 08:00", 1, "espiritual",
    notes="⭐ Fechar o círculo: a jornada começou aqui no Dia 2. Gratuito.",
    ticket=False, opening="09:30", closing="17:30", duration=75)
visit(p["id"], "Última caminhada por Belém", 2, "cultural", ticket=False, duration=45)
visit(p["id"], "🥐 Pastéis de Belém — despedida obrigatória (~€3)", 3, "alimentação", duration=30)
visit(p["id"], "Compras finais de lembrança: latas de sardinha, azulejos, bordados (~€20–30)", 4, "compras", duration=60)
visit(p["id"], "Almoço de despedida com vista para o Tejo (~€20–25)", 5, "alimentação", duration=75)
visit(p["id"], "Fazer as malas", 6, "logística", duration=60)
visit(p["id"], "🙏 Oração de gratidão no miradouro favorito", 7, "espiritual", ticket=False, duration=30)

# ── DIA 28 — 5 Mai — Retorno ao Brasil ───────────────────────────────────────
p = plan("fatima", "2026-05-05", 28,
    notes="Retorno ao Brasil. Metrô Linha Verde → aeroporto. Chegar 3h antes.",
    transport_note="🚇 Metrô Linha Verde → Aeroporto Humberto Delgado (30 min, €1,65).",
    is_travel=True)
visit(p["id"], "Café da manhã final em Lisboa", 1, "alimentação", duration=30)
visit(p["id"], "🚇 Metrô Linha Verde → Aeroporto Humberto Delgado (30 min, €1,65)", 2, "transporte",
    ticket=True, price=1.65, duration=30)
visit(p["id"], "✈️ Voo de retorno ao Brasil — fim da peregrinação", 3, "transporte",
    notes="Chegar 3h antes do voo. Levar lembranças, fé renovada e memórias para toda a vida.",
    duration=60)

print("  → 28 planos diários + visitas criados")

# ─── 7. ATIVIDADES COMPLEMENTARES POR DESTINO ────────────────────────────────
print("Criando atividades complementares...")

def activity(dest_key, name, date_, time_=None, desc=None, cost=None, currency="EUR"):
    return post(f"/destinations/{dest_ids[dest_key]}/activities", {
        "name": name, "activity_date": date_, "activity_time": time_,
        "description": desc, "estimated_cost": cost, "currency_code": currency,
    })

# Lisboa
activity("lisboa", "Lisboa Card 72h — 2 cartões", "2026-04-08", "15:00",
    "Ativar SOMENTE às ~15:00 após check-in. NÃO ativar no aeroporto. 52 atrações gratuitas + transporte ilimitado. Economia estimada: €66 líquido (€190 em entradas - €124 do cartão).",
    124.0, "EUR")
activity("lisboa", "Compras de casaco para Francisca — LX Factory", "2026-04-08", "10:00",
    "Lojas vintage e designers independentes. Rua Rodrigues de Faria 103. Orçamento: €10–35.", 25.0, "EUR")
activity("lisboa", "Excursão opcional a Sintra — Palácio da Pena (10% desc.) ou Quinta da Regaleira (20% desc.)",
    "2026-04-09", None, "Desconto com Lisboa Card. Trem incluso no card.", 20.0, "EUR")

# Roma
activity("roma", "Coliseu + Foro Romano — RESERVAR em coopculture.it", "2026-04-13", "09:00",
    "€16/pp. Reservar online para evitar 3h de fila. Inclui Palatino.", 32.0, "EUR")
activity("roma", "Museus do Vaticano + Capela Sistina — RESERVAR em museivaticani.va", "2026-04-15", "08:00",
    "€17/pp. Chegar às 08:00. Skip 3h de fila com reserva online.", 34.0, "EUR")
activity("roma", "Basílica de São Clemente — camadas arqueológicas séc. IV–XII", "2026-04-13", "09:00",
    "~€10/pp. Uma das experiências mais únicas de Roma — três camadas históricas.", 20.0, "EUR")

# Pádua
activity("padua", "Cappella degli Scrovegni — RESERVA OBRIGATÓRIA (bookingpadova.it)", "2026-04-23", "09:00",
    "€15/pp. Reserva online OBRIGATÓRIA. Afrescos mais importantes de Giotto.", 30.0, "EUR")

# Veneza
activity("mestre", "Bilhete vaporetto — Linha 1 Canal Grande (passe diário €9,50)", "2026-04-24", None,
    "Melhor forma de ver o Canal Grande.", 9.50, "EUR")

# Paris
activity("paris", "Sainte-Chapelle — vitrais góticos séc. XIII (€13/pp)", "2026-04-29", "09:00",
    "Os vitrais mais bonitos do mundo.", 26.0, "EUR")
activity("paris", "Torre Eiffel — reservar online (€29/pp topo / €11 1º andar)", "2026-04-30", "09:00",
    "Ou admirar do Champ de Mars gratuitamente.", 22.0, "EUR")
activity("paris", "Louvre OU Musée d'Orsay — escolher um (~€15–22/pp)", "2026-04-30", None,
    "Escolher apenas um. Entrada gratuita para menores de 26 anos da UE.", 30.0, "EUR")

print("  → 12 atividades complementares criadas")
print()
print("=" * 60)
print("✅ EUROPA-2026 CRIADA COM SUCESSO!")
print(f"   Trip ID: {trip_id}")
print(f"   Acesse: http://travel-log.jaco.lab/trips/{trip_id}")
print("=" * 60)
print()
print("📊 RESUMO FINANCEIRO:")
print("   Wise EUR:        €4.000,00 (primário)")
print("   Kast USD:        $1.500,00 (reserva)")
print("   BRL emergência:  R$10.000,00")
print()
print("   Fixo comprometido: €2.207,00")
print("   Variável/dia:      €61,79/dia")
print("   Meta diária:       🟢 ≤€62 | 🟡 €62–80 | 🔴 >€80")
print()
print("⚠️  ALERTAS CRÍTICOS PENDENTES:")
print("   🔴 Até 5 ABR:  Transferir €312 via Wise → Terminal Guest House 2 Roma")
print("   🔴 Até 4 ABR:  Cancelamento gratuito The Bridge Lisboa expira")
print("   🟠 Antes da viagem: Reservar Cappella degli Scrovegni (bookingpadova.it)")
print("   🟠 Antes da viagem: Reservar Museus do Vaticano (museivaticani.va)")
print("   🟠 Antes da viagem: Reservar Coliseu (coopculture.it)")
print("   🟠 Até 11 ABR: LIGAR para hotel Roma +39 393 606 4301 (chegada meia-noite)")
print("   ⏰ 27 ABR:     ALARME 05:00 — trem Bérgamo→Milão 05:40 para excursão Bernina")
